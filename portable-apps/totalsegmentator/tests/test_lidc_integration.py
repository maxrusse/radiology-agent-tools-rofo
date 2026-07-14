import os
from pathlib import Path

import pytest

from app.dicom_service import scan_dicom_folder


TEST_DICOM = os.environ.get("TOTALSEG_TEST_DICOM", "")
LIDC_CASE = Path(TEST_DICOM) if TEST_DICOM else None


@pytest.mark.skipif(
    LIDC_CASE is None or not LIDC_CASE.exists(),
    reason="TOTALSEG_TEST_DICOM ist nicht auf einen vorhandenen DICOM-Testfall gesetzt",
)
def test_lidc_case_has_processable_ct_series() -> None:
    assert LIDC_CASE is not None
    session = scan_dicom_folder(str(LIDC_CASE), max_files=1000)
    series = list(session.series.values())
    assert session.dicom_files >= 100
    assert any(item.modality == "CT" and item.can_process for item in series)
    assert sum(item.recommended for item in series) == 1
