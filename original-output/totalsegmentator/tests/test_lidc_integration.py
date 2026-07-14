from pathlib import Path

import pytest

from app.dicom_service import scan_dicom_folder


LIDC_CASE = Path(r"C:\Users\<USERNAME>\code\work\TCIA_LIDC-IDRI\lidc_idri\LIDC-IDRI-0001")


@pytest.mark.skipif(not LIDC_CASE.exists(), reason="Lokaler LIDC-Testfall fehlt")
def test_lidc_case_has_processable_ct_series() -> None:
    session = scan_dicom_folder(str(LIDC_CASE), max_files=1000)
    series = list(session.series.values())
    assert session.dicom_files >= 100
    assert any(item.modality == "CT" and item.can_process for item in series)
    assert sum(item.recommended for item in series) == 1
