from __future__ import annotations

import os
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = BASE_DIR / "static"
RUNTIME_DIR = Path(os.environ.get("TOTALSEG_APP_RUNTIME", BASE_DIR / ".runtime")).resolve()
RUNTIME_DIR.mkdir(parents=True, exist_ok=True)
(RUNTIME_DIR / "jobs").mkdir(exist_ok=True)

DEFAULT_DICOM_PATH = os.environ.get(
    "TOTALSEG_DEFAULT_DICOM",
    r"C:\Users\<USERNAME>\code\work\TCIA_LIDC-IDRI\lidc_idri\LIDC-IDRI-0001",
)
MAX_SCAN_FILES = int(os.environ.get("TOTALSEG_MAX_SCAN_FILES", "20000"))
MAX_SCAN_SESSIONS = int(os.environ.get("TOTALSEG_MAX_SCAN_SESSIONS", "12"))
