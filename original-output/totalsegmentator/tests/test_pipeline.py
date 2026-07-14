from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import SimpleITK as sitk
from PIL import Image
from pypdf import PdfReader

from app.dicom_service import scan_dicom_folder
from app.imaging import consolidate_masks, prepare_dicom_volume, render_slice
from app.reporting import build_report


def test_scan_and_prepare_synthetic_series(synthetic_dicom_series: Path, tmp_path: Path) -> None:
    session = scan_dicom_folder(str(synthetic_dicom_series), max_files=100)
    assert session.dicom_files == 6
    assert len(session.series) == 1
    series = next(iter(session.series.values()))
    assert series.can_process
    assert series.recommended
    assert series.estimated_spacing_mm == 2.5

    job_dir = tmp_path / "job"
    job_dir.mkdir()
    metadata = prepare_dicom_volume(series.ordered_files(), job_dir, "CT")
    assert metadata["orientation"] == "LPS"
    assert metadata["shape"] == [6, 32, 32]
    assert metadata["orientation_markers"] == {"left": "R", "right": "L", "top": "A", "bottom": "P"}
    assert (job_dir / "input.nii.gz").exists()


def test_mask_volumes_overlay_and_pdf(tmp_path: Path) -> None:
    job_dir = tmp_path / "job"
    masks_dir = job_dir / "segmentations"
    masks_dir.mkdir(parents=True)
    volume_array = np.linspace(-1000, 800, 5 * 20 * 20, dtype=np.float32).reshape(5, 20, 20)
    reference = sitk.GetImageFromArray(volume_array)
    reference.SetSpacing((0.8, 0.8, 2.5))
    sitk.WriteImage(reference, str(job_dir / "input.nii.gz"))
    np.save(job_dir / "volume.npy", volume_array)

    liver = np.zeros_like(volume_array, dtype=np.uint8)
    liver[1:4, 4:14, 4:14] = 1
    liver_image = sitk.GetImageFromArray(liver)
    liver_image.CopyInformation(reference)
    sitk.WriteImage(liver_image, str(masks_dir / "liver.nii.gz"))

    volumes = consolidate_masks(job_dir, masks_dir)
    assert len(volumes) == 1
    assert volumes[0]["name"] == "liver"
    assert volumes[0]["voxel_count"] == 300
    assert volumes[0]["volume_ml"] == 0.48

    png = render_slice(job_dir, 2, level=40, width=400, opacity=0.55, visible_names={"liver"})
    image_path = tmp_path / "slice.png"
    image_path.write_bytes(png)
    with Image.open(image_path) as image:
        assert image.size == (20, 20)
        assert image.mode == "RGB"

    job = {
        "id": "test-job-001",
        "state": "completed",
        "source": {
            "root": str(tmp_path),
            "series_uid": "1.2.3.4",
            "study_uid": "1.2.3",
            "patient_id": "TEST-001",
            "study_date": "20260115",
            "series_description": "Thorax Standard",
            "modality": "CT",
            "instances": 5,
        },
        "volume": {"spacing_xyz_mm": [0.8, 0.8, 2.5]},
        "volumes": volumes,
        "segmentation": {"task": "total", "resolution": "3 mm (schnell)", "device": "cpu", "version": "2.15.0"},
    }
    report_path = build_report(
        job,
        tmp_path / "report.pdf",
        score=2,
        evaluator="Dr. Test & Team <West>",
        comment="Plausibel & vollständig.",
    )
    reader = PdfReader(str(report_path))
    text = "\n".join(page.extract_text() or "" for page in reader.pages)
    assert "AI-RADS 2" in text
    assert "Maskenvolumina" in text
    assert "Dr. Test & Team <West>" in text
    assert "0,48" in text


def test_volume_metadata_is_json_serializable(synthetic_dicom_series: Path, tmp_path: Path) -> None:
    session = scan_dicom_folder(str(synthetic_dicom_series), max_files=100)
    series = next(iter(session.series.values()))
    job_dir = tmp_path / "job-json"
    job_dir.mkdir()
    metadata = prepare_dicom_volume(series.ordered_files(), job_dir, "CT")
    assert json.loads(json.dumps(metadata))["slice_count"] == 6
