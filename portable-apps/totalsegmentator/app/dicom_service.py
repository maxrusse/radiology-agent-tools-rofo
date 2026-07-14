from __future__ import annotations

import math
import os
import uuid
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable

import numpy as np
import pydicom
from pydicom.errors import InvalidDicomError


HEADER_TAGS = [
    "PatientID",
    "PatientName",
    "StudyInstanceUID",
    "SeriesInstanceUID",
    "SOPInstanceUID",
    "Modality",
    "SeriesDescription",
    "StudyDescription",
    "ProtocolName",
    "SeriesNumber",
    "InstanceNumber",
    "Rows",
    "Columns",
    "PixelSpacing",
    "SliceThickness",
    "SpacingBetweenSlices",
    "ImageOrientationPatient",
    "ImagePositionPatient",
    "ImageType",
    "FrameOfReferenceUID",
    "PhotometricInterpretation",
    "BitsStored",
    "RescaleSlope",
    "RescaleIntercept",
    "Manufacturer",
    "ManufacturerModelName",
    "StudyDate",
    "AcquisitionDate",
    "BodyPartExamined",
    "NumberOfFrames",
]


class ScanError(RuntimeError):
    def __init__(self, message: str, *, code: str = "scan_error", suggestions: list[str] | None = None):
        super().__init__(message)
        self.code = code
        self.suggestions = suggestions or []


@dataclass
class InstanceHeader:
    path: Path
    sop_uid: str
    instance_number: int | None
    rows: int | None
    columns: int | None
    pixel_spacing: tuple[float, float] | None
    slice_thickness: float | None
    position: tuple[float, float, float] | None
    orientation: tuple[float, ...] | None
    frame_uid: str


@dataclass
class SeriesRecord:
    uid: str
    modality: str
    patient_id: str
    patient_name: str
    study_uid: str
    study_date: str
    study_description: str
    series_description: str
    protocol_name: str
    series_number: str
    manufacturer: str
    model_name: str
    body_part: str
    image_type: list[str]
    instances: list[InstanceHeader] = field(default_factory=list)
    issues: list[dict[str, str]] = field(default_factory=list)
    estimated_spacing_mm: float | None = None
    suitability: int = 0
    recommended: bool = False

    @property
    def can_process(self) -> bool:
        return not any(item["severity"] == "error" for item in self.issues)

    def ordered_files(self) -> list[Path]:
        positions = [instance.position for instance in self.instances]
        orientations = [instance.orientation for instance in self.instances if instance.orientation]
        if orientations and all(position is not None for position in positions):
            row = np.asarray(orientations[0][:3], dtype=float)
            column = np.asarray(orientations[0][3:], dtype=float)
            normal = np.cross(row, column)
            return [
                instance.path
                for instance in sorted(
                    self.instances,
                    key=lambda item: float(np.dot(np.asarray(item.position), normal)),
                )
            ]
        if all(instance.instance_number is not None for instance in self.instances):
            return [instance.path for instance in sorted(self.instances, key=lambda item: item.instance_number or 0)]
        return [instance.path for instance in sorted(self.instances, key=lambda item: str(item.path).lower())]

    def public_dict(self) -> dict[str, Any]:
        first = self.instances[0] if self.instances else None
        return {
            "id": self.uid,
            "modality": self.modality,
            "patient_id": self.patient_id,
            "study_date": self.study_date,
            "study_description": self.study_description,
            "series_description": self.series_description or "Unbenannte Serie",
            "protocol_name": self.protocol_name,
            "series_number": self.series_number,
            "manufacturer": " ".join(part for part in (self.manufacturer, self.model_name) if part),
            "body_part": self.body_part,
            "instances": len(self.instances),
            "matrix": f"{first.columns} x {first.rows}" if first and first.rows and first.columns else "unbekannt",
            "pixel_spacing_mm": list(first.pixel_spacing) if first and first.pixel_spacing else None,
            "slice_spacing_mm": self.estimated_spacing_mm,
            "issues": self.issues,
            "suitability": self.suitability,
            "can_process": self.can_process,
            "recommended": self.recommended,
            "series_uid": self.uid,
            "study_uid": self.study_uid,
        }


@dataclass
class ScanSession:
    id: str
    root: Path
    series: dict[str, SeriesRecord]
    skipped_files: int
    dicom_files: int

    def public_dict(self) -> dict[str, Any]:
        ordered = sorted(
            self.series.values(),
            key=lambda item: (not item.recommended, not item.can_process, -item.suitability, -len(item.instances)),
        )
        return {
            "scan_id": self.id,
            "root": str(self.root),
            "dicom_files": self.dicom_files,
            "skipped_files": self.skipped_files,
            "series": [record.public_dict() for record in ordered],
        }


def _clean(value: Any) -> str:
    if value is None:
        return ""
    return str(value).strip().replace("^", " ")


def _float_tuple(value: Any, expected: int) -> tuple[float, ...] | None:
    if value is None:
        return None
    try:
        result = tuple(float(item) for item in value)
    except (TypeError, ValueError):
        return None
    if len(result) != expected or not all(math.isfinite(item) for item in result):
        return None
    return result


def _safe_int(value: Any) -> int | None:
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _safe_float(value: Any) -> float | None:
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    return result if math.isfinite(result) else None


def _candidate_files(root: Path, max_files: int) -> list[Path]:
    candidates: list[Path] = []
    for directory, _, filenames in os.walk(root):
        for filename in filenames:
            if filename.startswith("."):
                continue
            path = Path(directory) / filename
            if path.suffix.lower() not in {"", ".dcm", ".dicom", ".ima"}:
                continue
            candidates.append(path)
            if len(candidates) > max_files:
                suggestions = [str(item) for item in sorted(root.iterdir()) if item.is_dir()][:50]
                formatted_limit = f"{max_files:,}".replace(",", ".")
                raise ScanError(
                    f"Der Ordner enthält mehr als {formatted_limit} mögliche DICOM-Dateien. Bitte einen Studien- oder Patientenordner wählen.",
                    code="too_many_files",
                    suggestions=suggestions,
                )
    if not candidates:
        raise ScanError("Im gewählten Ordner wurden keine möglichen DICOM-Dateien gefunden.", code="no_files")
    return candidates


def _read_header(path: Path) -> pydicom.dataset.FileDataset | None:
    try:
        return pydicom.dcmread(path, stop_before_pixels=True, specific_tags=HEADER_TAGS)
    except (InvalidDicomError, OSError, ValueError):
        return None


def scan_dicom_folder(root_value: str, max_files: int) -> ScanSession:
    root = Path(root_value).expanduser().resolve()
    if not root.exists():
        raise ScanError("Der angegebene Ordner existiert nicht.", code="path_missing")
    if not root.is_dir():
        raise ScanError("Der angegebene Pfad ist kein Ordner.", code="not_directory")

    groups: dict[str, SeriesRecord] = {}
    skipped = 0
    dicom_files = 0
    for path in _candidate_files(root, max_files):
        dataset = _read_header(path)
        if dataset is None:
            skipped += 1
            continue
        modality = _clean(getattr(dataset, "Modality", "")).upper()
        series_uid = _clean(getattr(dataset, "SeriesInstanceUID", ""))
        if modality not in {"CT", "MR"} or not series_uid:
            skipped += 1
            continue
        dicom_files += 1
        image_type_value = getattr(dataset, "ImageType", [])
        image_type = [_clean(value).upper() for value in image_type_value] if image_type_value else []
        record = groups.get(series_uid)
        if record is None:
            record = SeriesRecord(
                uid=series_uid,
                modality=modality,
                patient_id=_clean(getattr(dataset, "PatientID", "")) or "Nicht angegeben",
                patient_name=_clean(getattr(dataset, "PatientName", "")),
                study_uid=_clean(getattr(dataset, "StudyInstanceUID", "")),
                study_date=_clean(getattr(dataset, "StudyDate", "")),
                study_description=_clean(getattr(dataset, "StudyDescription", "")),
                series_description=_clean(getattr(dataset, "SeriesDescription", "")),
                protocol_name=_clean(getattr(dataset, "ProtocolName", "")),
                series_number=_clean(getattr(dataset, "SeriesNumber", "")),
                manufacturer=_clean(getattr(dataset, "Manufacturer", "")),
                model_name=_clean(getattr(dataset, "ManufacturerModelName", "")),
                body_part=_clean(getattr(dataset, "BodyPartExamined", "")),
                image_type=image_type,
            )
            groups[series_uid] = record
        record.instances.append(
            InstanceHeader(
                path=path,
                sop_uid=_clean(getattr(dataset, "SOPInstanceUID", "")),
                instance_number=_safe_int(getattr(dataset, "InstanceNumber", None)),
                rows=_safe_int(getattr(dataset, "Rows", None)),
                columns=_safe_int(getattr(dataset, "Columns", None)),
                pixel_spacing=_float_tuple(getattr(dataset, "PixelSpacing", None), 2),
                slice_thickness=_safe_float(getattr(dataset, "SliceThickness", None)),
                position=_float_tuple(getattr(dataset, "ImagePositionPatient", None), 3),
                orientation=_float_tuple(getattr(dataset, "ImageOrientationPatient", None), 6),
                frame_uid=_clean(getattr(dataset, "FrameOfReferenceUID", "")),
            )
        )

    if not groups:
        raise ScanError("Es wurden keine verarbeitbaren CT- oder MRT-Serien gefunden.", code="no_series")
    for record in groups.values():
        _validate_series(record)
    eligible = [record for record in groups.values() if record.can_process]
    if eligible:
        max(eligible, key=lambda item: (item.suitability, len(item.instances))).recommended = True
    return ScanSession(str(uuid.uuid4()), root, groups, skipped, dicom_files)


def _issue(record: SeriesRecord, severity: str, code: str, message: str) -> None:
    record.issues.append({"severity": severity, "code": code, "message": message})


def _unique(values: Iterable[Any]) -> set[Any]:
    return {value for value in values if value not in (None, "")}


def _validate_series(record: SeriesRecord) -> None:
    instances = record.instances
    if len(instances) < 3:
        _issue(record, "error", "too_few_slices", "Weniger als drei Schichten; keine 3D-Serie.")

    matrices = _unique((item.rows, item.columns) for item in instances)
    matrix_values = {value for pair in matrices for value in pair}
    if not matrices or None in matrix_values:
        _issue(record, "error", "missing_matrix", "Bildmatrix ist nicht vollständig dokumentiert.")
    elif len(matrices) > 1:
        _issue(record, "error", "mixed_matrix", "Uneinheitliche Bildmatrix innerhalb der Serie.")

    spacings = [item.pixel_spacing for item in instances if item.pixel_spacing]
    if len(spacings) != len(instances):
        _issue(record, "error", "missing_pixel_spacing", "Pixelabstand fehlt in mindestens einer Schicht.")
    elif max(np.max(np.abs(np.asarray(value) - np.asarray(spacings[0]))) for value in spacings) > 1e-3:
        _issue(record, "error", "mixed_pixel_spacing", "Uneinheitlicher Pixelabstand innerhalb der Serie.")

    orientations = [item.orientation for item in instances if item.orientation]
    positions = [item.position for item in instances if item.position]
    if len(orientations) != len(instances) or len(positions) != len(instances):
        _issue(record, "error", "missing_geometry", "Orientierungs- oder Positionsangaben fehlen.")
    else:
        orientation_delta = max(
            float(np.max(np.abs(np.asarray(value) - np.asarray(orientations[0])))) for value in orientations
        )
        if orientation_delta > 1e-3:
            _issue(record, "error", "mixed_orientation", "Wechselnde Bildausrichtung innerhalb der Serie.")
        row = np.asarray(orientations[0][:3])
        column = np.asarray(orientations[0][3:])
        normal = np.cross(row, column)
        if abs(np.dot(row, column)) > 1e-3 or abs(np.linalg.norm(normal) - 1.0) > 1e-2:
            _issue(record, "error", "invalid_orientation", "Richtungskosinus sind nicht orthonormal.")
        else:
            projected = sorted(float(np.dot(np.asarray(value), normal)) for value in positions)
            differences = np.diff(projected)
            nonzero = differences[np.abs(differences) > 1e-3]
            if len(nonzero) != len(differences):
                _issue(record, "error", "duplicate_position", "Doppelte Schichtpositionen erkannt.")
            if len(nonzero):
                median = float(np.median(np.abs(nonzero)))
                record.estimated_spacing_mm = round(median, 3)
                tolerance = max(0.3, median * 0.2)
                if np.max(np.abs(np.abs(nonzero) - median)) > tolerance:
                    _issue(record, "warning", "slice_gap", "Unregelmäßige Schichtabstände oder Lücken erkannt.")

    frames = _unique(item.frame_uid for item in instances)
    if len(frames) > 1:
        _issue(record, "error", "mixed_frame", "Mehrere Frame-of-Reference-UIDs in einer Serie.")
    elif not frames:
        _issue(record, "warning", "missing_frame", "Frame-of-Reference-UID fehlt.")

    sop_uids = [item.sop_uid for item in instances if item.sop_uid]
    if len(sop_uids) != len(set(sop_uids)):
        _issue(record, "error", "duplicate_instance", "Doppelte SOP-Instanzen erkannt.")

    description = f"{record.series_description} {record.protocol_name}".upper()
    if any(token in record.image_type for token in ("LOCALIZER", "SCOUT")) or any(
        token in description for token in ("LOCALIZER", "SCOUT", "TOPOGRAM", "SURVIEW")
    ):
        _issue(record, "warning", "localizer", "Die Serie wirkt wie ein Localizer/Scout und ist nicht empfohlen.")

    if record.modality == "MR" and len(instances) < 16:
        _issue(record, "warning", "short_mr", "Kurze MRT-Serie; Abdeckung vor Segmentierung prüfen.")

    errors = sum(item["severity"] == "error" for item in record.issues)
    warnings = sum(item["severity"] == "warning" for item in record.issues)
    score = 100 - errors * 40 - warnings * 8
    score += min(8, int(math.log2(max(1, len(instances)))))
    record.suitability = max(0, min(100, score))
