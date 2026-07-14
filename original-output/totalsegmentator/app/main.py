from __future__ import annotations

import threading
from collections import OrderedDict
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, field_validator

from .config import DEFAULT_DICOM_PATH, MAX_SCAN_FILES, MAX_SCAN_SESSIONS, STATIC_DIR
from .dicom_service import ScanError, ScanSession, scan_dicom_folder
from .imaging import render_slice
from .reporting import build_report
from .segmentation import JobManager


app = FastAPI(
    title="TotalSegmentator Lokal",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url=None,
)
jobs = JobManager()
scan_sessions: OrderedDict[str, ScanSession] = OrderedDict()
scan_lock = threading.RLock()


class ScanRequest(BaseModel):
    path: str = Field(min_length=1, max_length=2048)


class PrepareRequest(BaseModel):
    scan_id: str
    series_id: str


class SegmentRequest(BaseModel):
    fast: bool = True
    device: str = "auto"

    @field_validator("device")
    @classmethod
    def valid_device(cls, value: str) -> str:
        if value not in {"auto", "cpu", "gpu", "mps"} and not value.startswith("gpu:"):
            raise ValueError("Unbekanntes Rechengerät")
        return value


class ReportRequest(BaseModel):
    score: int = Field(ge=1, le=5)
    evaluator: str = Field(default="", max_length=160)
    comment: str = Field(default="", max_length=4000)


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "TotalSegmentator Lokal"}


@app.get("/api/config")
def configuration() -> dict[str, object]:
    return {
        "default_dicom_path": DEFAULT_DICOM_PATH,
        "max_scan_files": MAX_SCAN_FILES,
        "system": jobs.system_status(),
    }


@app.post("/api/scan")
def scan(request: ScanRequest) -> dict[str, object]:
    try:
        session = scan_dicom_folder(request.path, MAX_SCAN_FILES)
    except ScanError as error:
        raise HTTPException(
            status_code=422,
            detail={"code": error.code, "message": str(error), "suggestions": error.suggestions},
        ) from error
    with scan_lock:
        scan_sessions[session.id] = session
        scan_sessions.move_to_end(session.id)
        while len(scan_sessions) > MAX_SCAN_SESSIONS:
            scan_sessions.popitem(last=False)
    return session.public_dict()


@app.post("/api/prepare")
def prepare(request: PrepareRequest) -> dict[str, object]:
    with scan_lock:
        session = scan_sessions.get(request.scan_id)
    if session is None:
        raise HTTPException(status_code=404, detail="Scan-Sitzung nicht gefunden. Bitte Ordner erneut einlesen.")
    series = session.series.get(request.series_id)
    if series is None:
        raise HTTPException(status_code=404, detail="Serie nicht gefunden.")
    if not series.can_process:
        raise HTTPException(status_code=422, detail="Die Serie hat kritische Geometriefehler und kann nicht verarbeitet werden.")
    try:
        return jobs.prepare(session, series)
    except Exception as error:
        raise HTTPException(status_code=422, detail=f"DICOM-Laden fehlgeschlagen: {error}") from error


@app.get("/api/jobs/{job_id}")
def job_status(job_id: str) -> dict[str, object]:
    try:
        return jobs.public(job_id)
    except KeyError as error:
        raise HTTPException(status_code=404, detail="Auftrag nicht gefunden.") from error


@app.post("/api/jobs/{job_id}/segment")
def start_segmentation(job_id: str, request: SegmentRequest) -> dict[str, object]:
    try:
        return jobs.start(job_id, fast=request.fast, device=request.device)
    except KeyError as error:
        raise HTTPException(status_code=404, detail="Auftrag nicht gefunden.") from error
    except RuntimeError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error


@app.get("/api/jobs/{job_id}/slice")
def slice_image(
    job_id: str,
    index: int = Query(ge=0),
    level: float = Query(),
    width: float = Query(gt=0),
    opacity: float = Query(default=0.55, ge=0, le=1),
    visible: str | None = Query(default=None),
) -> Response:
    try:
        job = jobs.get_internal(job_id)
    except KeyError as error:
        raise HTTPException(status_code=404, detail="Auftrag nicht gefunden.") from error
    if not job.get("volume"):
        raise HTTPException(status_code=409, detail="Volumen ist noch nicht verfügbar.")
    visible_names = None if visible is None else {name for name in visible.split(",") if name}
    try:
        image = render_slice(Path(job["job_dir"]), index, level, width, opacity, visible_names)
    except Exception as error:
        raise HTTPException(status_code=422, detail=f"Schichtdarstellung fehlgeschlagen: {error}") from error
    return Response(content=image, media_type="image/png", headers={"Cache-Control": "no-store"})


@app.post("/api/jobs/{job_id}/report")
def create_report(job_id: str, request: ReportRequest) -> FileResponse:
    try:
        job = jobs.get_internal(job_id)
    except KeyError as error:
        raise HTTPException(status_code=404, detail="Auftrag nicht gefunden.") from error
    if job["state"] != "completed" or not job.get("volumes"):
        raise HTTPException(status_code=409, detail="Der Bericht ist erst nach abgeschlossener Segmentierung verfügbar.")
    report_path = Path(job["job_dir"]) / "TotalSegmentator_Ergebnisbericht.pdf"
    try:
        build_report(
            job,
            report_path,
            score=request.score,
            evaluator=request.evaluator,
            comment=request.comment,
        )
    except Exception as error:
        raise HTTPException(status_code=500, detail=f"PDF-Erstellung fehlgeschlagen: {error}") from error
    return FileResponse(
        report_path,
        media_type="application/pdf",
        filename=f"TotalSegmentator_Bericht_{job_id[:8]}.pdf",
    )


app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="static")
