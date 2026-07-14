from __future__ import annotations

import json
from io import BytesIO
from pathlib import Path
from typing import Any

import numpy as np
import SimpleITK as sitk
from PIL import Image

from .labels import german_label


PALETTE = [
    "#31C48D",
    "#FF6B6B",
    "#4D96FF",
    "#F4B942",
    "#B57EDC",
    "#00A6A6",
    "#EF8354",
    "#7DC95E",
    "#E056FD",
    "#5DA9E9",
    "#F08A5D",
    "#8AC926",
    "#C44569",
    "#2EC4B6",
    "#FFCA3A",
    "#8D99AE",
]


def _hex_rgb(value: str) -> np.ndarray:
    return np.asarray(tuple(int(value[index : index + 2], 16) for index in (1, 3, 5)), dtype=np.float32)


def prepare_dicom_volume(files: list[Path], job_dir: Path, modality: str) -> dict[str, Any]:
    reader = sitk.ImageSeriesReader()
    reader.MetaDataDictionaryArrayUpdateOn()
    reader.LoadPrivateTagsOn()
    reader.SetFileNames([str(path) for path in files])
    image = reader.Execute()
    if image.GetDimension() != 3 or min(image.GetSize()) < 2:
        raise RuntimeError("Die ausgewählte Serie konnte nicht als 3D-Volumen geladen werden.")

    image = sitk.DICOMOrient(image, "LPS")
    image = sitk.Cast(image, sitk.sitkFloat32)
    input_path = job_dir / "input.nii.gz"
    sitk.WriteImage(image, str(input_path), True)

    array = sitk.GetArrayFromImage(image).astype(np.float32, copy=False)
    np.save(job_dir / "volume.npy", array, allow_pickle=False)
    finite = array[np.isfinite(array)]
    if finite.size:
        sample = finite[:: max(1, finite.size // 1_000_000)]
        low, high = (float(value) for value in np.percentile(sample, (1.0, 99.0)))
    else:
        low, high = 0.0, 1.0
    if high <= low:
        high = low + 1.0

    if modality == "CT":
        default_level, default_width = 40.0, 400.0
    else:
        default_level = (low + high) / 2.0
        default_width = high - low

    metadata = {
        "shape": [int(value) for value in array.shape],
        "size_xyz": [int(value) for value in image.GetSize()],
        "spacing_xyz_mm": [round(float(value), 5) for value in image.GetSpacing()],
        "origin_lps_mm": [round(float(value), 5) for value in image.GetOrigin()],
        "direction_lps": [round(float(value), 7) for value in image.GetDirection()],
        "orientation": "LPS",
        "orientation_markers": {"left": "R", "right": "L", "top": "A", "bottom": "P"},
        "slice_count": int(array.shape[0]),
        "default_slice": int(array.shape[0] // 2),
        "default_window": {"level": round(default_level, 2), "width": round(max(1.0, default_width), 2)},
        "intensity_range": {"low": round(low, 2), "high": round(high, 2)},
        "input_nifti": str(input_path),
    }
    (job_dir / "volume.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    return metadata


def _same_geometry(image: sitk.Image, reference: sitk.Image) -> bool:
    if image.GetSize() != reference.GetSize():
        return False
    checks = (
        (image.GetSpacing(), reference.GetSpacing(), 1e-4),
        (image.GetOrigin(), reference.GetOrigin(), 1e-3),
        (image.GetDirection(), reference.GetDirection(), 1e-5),
    )
    return all(np.allclose(left, right, atol=tolerance, rtol=0) for left, right, tolerance in checks)


def consolidate_masks(job_dir: Path, output_dir: Path) -> list[dict[str, Any]]:
    reference = sitk.ReadImage(str(job_dir / "input.nii.gz"))
    shape = tuple(reversed(reference.GetSize()))
    label_path = job_dir / "labels.npy"
    labels = np.lib.format.open_memmap(label_path, mode="w+", dtype=np.uint16, shape=shape)
    labels[:] = 0
    voxel_volume_mm3 = float(np.prod(reference.GetSpacing()))
    volumes: list[dict[str, Any]] = []
    mask_files = sorted(
        path
        for path in output_dir.rglob("*.nii.gz")
        if path.name.lower() not in {"input.nii.gz", "preview.nii.gz"}
    )
    if not mask_files:
        raise RuntimeError("TotalSegmentator hat keine NIfTI-Masken erzeugt.")

    for path in mask_files:
        name = path.name.removesuffix(".nii.gz")
        mask = sitk.ReadImage(str(path))
        if not _same_geometry(mask, reference):
            mask = sitk.Resample(
                mask,
                reference,
                sitk.Transform(),
                sitk.sitkNearestNeighbor,
                0,
                sitk.sitkUInt8,
            )
        array = sitk.GetArrayViewFromImage(mask)
        foreground = np.asarray(array) > 0
        count = int(np.count_nonzero(foreground))
        if count == 0:
            continue
        label_id = len(volumes) + 1
        labels[foreground] = label_id
        color = PALETTE[(label_id - 1) % len(PALETTE)]
        volumes.append(
            {
                "id": label_id,
                "name": name,
                "display_name": german_label(name),
                "voxel_count": count,
                "volume_ml": round(count * voxel_volume_mm3 / 1000.0, 3),
                "color": color,
                "source_file": path.name,
                "calculation": "Anzahl Maskenvoxel x physikalisches Voxelvolumen",
            }
        )
    labels.flush()
    del labels
    if not volumes:
        raise RuntimeError("Die erzeugten Masken enthalten keine Vordergrundvoxel.")
    volumes.sort(key=lambda item: item["volume_ml"], reverse=True)
    (job_dir / "volumes.json").write_text(json.dumps(volumes, indent=2, ensure_ascii=False), encoding="utf-8")
    return volumes


def render_slice(
    job_dir: Path,
    index: int,
    level: float,
    width: float,
    opacity: float,
    visible_names: set[str] | None,
) -> bytes:
    volume = np.load(job_dir / "volume.npy", mmap_mode="r")
    index = max(0, min(int(index), volume.shape[0] - 1))
    width = max(1e-3, float(width))
    source = np.asarray(volume[index], dtype=np.float32)
    normalized = np.clip((source - (float(level) - width / 2.0)) / width, 0.0, 1.0)
    rgb = np.repeat((normalized[..., None] * 255.0), 3, axis=2)

    label_path = job_dir / "labels.npy"
    volume_path = job_dir / "volumes.json"
    if label_path.exists() and volume_path.exists() and opacity > 0:
        label_slice = np.load(label_path, mmap_mode="r")[index]
        volumes = json.loads(volume_path.read_text(encoding="utf-8"))
        opacity = max(0.0, min(1.0, float(opacity)))
        for item in volumes:
            if visible_names is not None and item["name"] not in visible_names:
                continue
            selected = label_slice == int(item["id"])
            if np.any(selected):
                rgb[selected] = rgb[selected] * (1.0 - opacity) + _hex_rgb(item["color"]) * opacity

    image = Image.fromarray(np.asarray(np.clip(rgb, 0, 255), dtype=np.uint8), mode="RGB")
    buffer = BytesIO()
    image.save(buffer, format="PNG", optimize=True)
    return buffer.getvalue()
