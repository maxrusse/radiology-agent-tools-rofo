from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import threading
import time
import uuid
from datetime import datetime, timezone
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from typing import Any

from .config import RUNTIME_DIR
from .dicom_service import ScanSession, SeriesRecord
from .imaging import consolidate_masks, prepare_dicom_volume


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


class JobManager:
    def __init__(self) -> None:
        self.jobs: dict[str, dict[str, Any]] = {}
        self.processes: dict[str, subprocess.Popen[str]] = {}
        self.lock = threading.RLock()

    def _write_job(self, job: dict[str, Any]) -> None:
        job_dir = Path(job["job_dir"])
        public = {key: value for key, value in job.items() if key not in {"job_dir"}}
        (job_dir / "job.json").write_text(json.dumps(public, indent=2, ensure_ascii=False), encoding="utf-8")

    def prepare(self, session: ScanSession, series: SeriesRecord) -> dict[str, Any]:
        job_id = str(uuid.uuid4())
        job_dir = RUNTIME_DIR / "jobs" / job_id
        job_dir.mkdir(parents=True)
        job = {
            "id": job_id,
            "job_dir": str(job_dir),
            "state": "preparing",
            "progress": 4,
            "message": "DICOM-Serie wird geordnet und geladen.",
            "created_at": _utc_now(),
            "updated_at": _utc_now(),
            "source": {
                "root": str(session.root),
                "scan_id": session.id,
                "series_uid": series.uid,
                "study_uid": series.study_uid,
                "patient_id": series.patient_id,
                "study_date": series.study_date,
                "series_description": series.series_description,
                "modality": series.modality,
                "instances": len(series.instances),
            },
            "series": series.public_dict(),
            "volume": None,
            "volumes": [],
            "segmentation": None,
            "error": None,
        }
        with self.lock:
            self.jobs[job_id] = job
            self._write_job(job)
        try:
            volume = prepare_dicom_volume(series.ordered_files(), job_dir, series.modality)
        except Exception as error:
            with self.lock:
                job.update(
                    state="failed",
                    progress=0,
                    message="Die DICOM-Serie konnte nicht geladen werden.",
                    error=str(error),
                    updated_at=_utc_now(),
                )
                self._write_job(job)
            raise
        with self.lock:
            job.update(
                state="prepared",
                progress=8,
                message="Serie geprüft und für die Segmentierung vorbereitet.",
                volume=volume,
                updated_at=_utc_now(),
            )
            self._write_job(job)
        return self.public(job_id)

    def public(self, job_id: str) -> dict[str, Any]:
        with self.lock:
            if job_id not in self.jobs:
                raise KeyError(job_id)
            job = self.jobs[job_id]
            return {key: value for key, value in job.items() if key != "job_dir"}

    def get_internal(self, job_id: str) -> dict[str, Any]:
        with self.lock:
            if job_id not in self.jobs:
                raise KeyError(job_id)
            return self.jobs[job_id]

    def _resolve_executable(self) -> str | None:
        configured = os.environ.get("TOTALSEG_EXECUTABLE", "").strip()
        if configured:
            candidate = Path(configured.strip('"'))
            return str(candidate) if candidate.exists() else shutil.which(configured)
        local_name = "TotalSegmentator.exe" if os.name == "nt" else "TotalSegmentator"
        local = Path(sys.executable).with_name(local_name)
        if local.exists():
            return str(local)
        return shutil.which("TotalSegmentator")

    def system_status(self) -> dict[str, Any]:
        executable = self._resolve_executable()
        try:
            installed_version = version("TotalSegmentator")
        except PackageNotFoundError:
            installed_version = None
        return {
            "ready": executable is not None,
            "executable": executable or "nicht gefunden",
            "version": installed_version,
            "runtime": sys.executable,
            "message": (
                "TotalSegmentator ist lokal verfügbar."
                if executable
                else "TotalSegmentator fehlt in der App-Umgebung. Installation gemäß README erforderlich."
            ),
        }

    def start(self, job_id: str, *, fast: bool, device: str) -> dict[str, Any]:
        with self.lock:
            job = self.get_internal(job_id)
            if job["state"] not in {"prepared", "failed"}:
                raise RuntimeError("Dieser Auftrag kann in seinem aktuellen Zustand nicht gestartet werden.")
            executable = self._resolve_executable()
            if not executable:
                raise RuntimeError("TotalSegmentator wurde nicht gefunden. Bitte die Segmentierungsabhängigkeiten installieren.")
            modality = job["source"]["modality"]
            task = "total_mr" if modality == "MR" else "total"
            job.update(
                state="queued",
                progress=10,
                message="Segmentierung wird gestartet.",
                error=None,
                updated_at=_utc_now(),
                segmentation={
                    "task": task,
                    "resolution": "3 mm (schnell)" if fast else "1,5 mm (Standard)",
                    "device": device,
                    "version": self.system_status()["version"],
                    "started_at": _utc_now(),
                    "finished_at": None,
                    "command": None,
                    "manifest": None,
                },
            )
            self._write_job(job)
        thread = threading.Thread(target=self._run, args=(job_id, fast, device), daemon=True)
        thread.start()
        return self.public(job_id)

    def _run(self, job_id: str, fast: bool, device: str) -> None:
        job = self.get_internal(job_id)
        job_dir = Path(job["job_dir"])
        output_dir = job_dir / f"segmentations-{int(time.time() * 1000)}"
        output_dir.mkdir(exist_ok=True)
        executable = self._resolve_executable()
        if not executable:
            self._fail(job_id, "TotalSegmentator wurde vor dem Start nicht mehr gefunden.")
            return
        task = job["segmentation"]["task"]
        manifest_path = job_dir / "totalsegmentator_manifest.json"
        command = [
            executable,
            "-i",
            str(job_dir / "input.nii.gz"),
            "-o",
            str(output_dir),
            "--task",
            task,
            "--statistics",
            "--report",
            str(manifest_path),
            "--nr_thr_saving",
            "1",
        ]
        if fast:
            command.append("--fast")
        if device in {"cpu", "gpu", "mps"} or device.startswith("gpu:"):
            command.extend(["--device", device])
        log_path = job_dir / "segmentation.log"
        with self.lock:
            job.update(state="running", progress=14, message="TotalSegmentator verarbeitet das Volumen.", updated_at=_utc_now())
            job["segmentation"]["command"] = command
            self._write_job(job)
        try:
            environment = os.environ.copy()
            environment["PYTHONUTF8"] = "1"
            creationflags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
            with log_path.open("w", encoding="utf-8", errors="replace") as log_file:
                process = subprocess.Popen(
                    command,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    env=environment,
                    creationflags=creationflags,
                )
                with self.lock:
                    self.processes[job_id] = process
                line_count = 0
                assert process.stdout is not None
                for line in process.stdout:
                    log_file.write(line)
                    log_file.flush()
                    line_count += 1
                    if line_count % 4 == 0:
                        with self.lock:
                            progress = min(86, 14 + int(72 * (1.0 - 1.0 / (1.0 + line_count / 35.0))))
                            job.update(progress=progress, message=_friendly_log_message(line), updated_at=_utc_now())
                            self._write_job(job)
                return_code = process.wait()
            with self.lock:
                self.processes.pop(job_id, None)
            if return_code != 0:
                tail = "\n".join(log_path.read_text(encoding="utf-8", errors="replace").splitlines()[-12:])
                raise RuntimeError(f"TotalSegmentator wurde mit Code {return_code} beendet.\n{tail}")

            with self.lock:
                job.update(progress=90, message="Masken werden geprüft und Volumina berechnet.", updated_at=_utc_now())
                self._write_job(job)
            volumes = consolidate_masks(job_dir, output_dir)
            manifest = None
            if manifest_path.exists():
                try:
                    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
                except (json.JSONDecodeError, OSError):
                    manifest = {"path": str(manifest_path), "note": "Manifest konnte nicht geparst werden."}
            with self.lock:
                job.update(
                    state="completed",
                    progress=100,
                    message=f"Segmentierung abgeschlossen: {len(volumes)} Masken.",
                    volumes=volumes,
                    updated_at=_utc_now(),
                )
                job["segmentation"]["finished_at"] = _utc_now()
                job["segmentation"]["manifest"] = manifest
                self._write_job(job)
        except Exception as error:
            self._fail(job_id, str(error))

    def _fail(self, job_id: str, message: str) -> None:
        with self.lock:
            job = self.get_internal(job_id)
            job.update(
                state="failed",
                progress=0,
                message="Segmentierung fehlgeschlagen.",
                error=message,
                updated_at=_utc_now(),
            )
            if job.get("segmentation"):
                job["segmentation"]["finished_at"] = _utc_now()
            self._write_job(job)


def _friendly_log_message(line: str) -> str:
    normalized = line.strip().lower()
    if "download" in normalized:
        return "Modellgewichte werden lokal bereitgestellt."
    if "saving" in normalized or "statistics" in normalized:
        return "Masken und Statistiken werden gespeichert."
    if "resampl" in normalized:
        return "Bilddaten werden für das Modell vorbereitet."
    if "predict" in normalized or "nnunet" in normalized:
        return "Anatomische Strukturen werden segmentiert."
    return "TotalSegmentator verarbeitet das Volumen."
