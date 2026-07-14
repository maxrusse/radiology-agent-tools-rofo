from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest
from pydicom.dataset import FileDataset, FileMetaDataset
from pydicom.uid import CTImageStorage, ExplicitVRLittleEndian, generate_uid


@pytest.fixture
def synthetic_dicom_series(tmp_path: Path) -> Path:
    root = tmp_path / "dicom"
    root.mkdir()
    study_uid = generate_uid()
    series_uid = generate_uid()
    frame_uid = generate_uid()
    for index in range(6):
        sop_uid = generate_uid()
        file_meta = FileMetaDataset()
        file_meta.MediaStorageSOPClassUID = CTImageStorage
        file_meta.MediaStorageSOPInstanceUID = sop_uid
        file_meta.TransferSyntaxUID = ExplicitVRLittleEndian
        file_meta.ImplementationClassUID = generate_uid()
        path = root / f"slice_{index:03d}.dcm"
        dataset = FileDataset(str(path), {}, file_meta=file_meta, preamble=b"\0" * 128)
        dataset.SOPClassUID = CTImageStorage
        dataset.SOPInstanceUID = sop_uid
        dataset.StudyInstanceUID = study_uid
        dataset.SeriesInstanceUID = series_uid
        dataset.FrameOfReferenceUID = frame_uid
        dataset.Modality = "CT"
        dataset.PatientID = "TEST-001"
        dataset.StudyDate = "20260115"
        dataset.SeriesNumber = "2"
        dataset.InstanceNumber = index + 1
        dataset.SeriesDescription = "Thorax Standard"
        dataset.ProtocolName = "CHEST"
        dataset.ImageType = ["ORIGINAL", "PRIMARY", "AXIAL"]
        dataset.PatientPosition = "HFS"
        dataset.Rows = 32
        dataset.Columns = 32
        dataset.PixelSpacing = [0.8, 0.8]
        dataset.SliceThickness = 2.5
        dataset.SpacingBetweenSlices = 2.5
        dataset.ImageOrientationPatient = [1, 0, 0, 0, 1, 0]
        dataset.ImagePositionPatient = [0, 0, index * 2.5]
        dataset.SamplesPerPixel = 1
        dataset.PhotometricInterpretation = "MONOCHROME2"
        dataset.BitsAllocated = 16
        dataset.BitsStored = 16
        dataset.HighBit = 15
        dataset.PixelRepresentation = 1
        dataset.RescaleIntercept = -1024
        dataset.RescaleSlope = 1
        pixels = (np.full((32, 32), 1000 + index * 10, dtype=np.int16))
        dataset.PixelData = pixels.tobytes()
        dataset.save_as(path, enforce_file_format=True)
    return root
