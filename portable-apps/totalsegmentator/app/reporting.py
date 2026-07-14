from __future__ import annotations

from datetime import datetime
from html import escape
from pathlib import Path
from typing import Any

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    KeepTogether,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)


AI_RADS = {
    1: ("Vollständig zuverlässig", "Ausgabe ohne relevante Einschränkung für den vorgesehenen Zweck nutzbar."),
    2: ("Im Wesentlichen zuverlässig", "Nur geringfügige Abweichungen; Nutzung nach regulärer ärztlicher Prüfung."),
    3: ("Eingeschränkt zuverlässig", "Relevante Unsicherheit oder Korrekturbedarf; gezielte Kontrolle erforderlich."),
    4: ("Nicht zuverlässig", "Wesentliche Fehler; Ausgabe muss übersteuert oder umfassend korrigiert werden."),
    5: ("Nicht verwertbar", "Fehlgeschlagene oder potenziell irreführende Ausgabe; nicht weiterverwenden."),
}

SCORE_COLORS = {
    1: colors.HexColor("#16856B"),
    2: colors.HexColor("#5D9632"),
    3: colors.HexColor("#C78B12"),
    4: colors.HexColor("#D35E32"),
    5: colors.HexColor("#B73545"),
}


def _safe(value: Any, fallback: str = "Nicht angegeben") -> str:
    text = str(value).strip() if value not in (None, "") else ""
    return text or fallback


def _xml(value: Any, fallback: str = "Nicht angegeben") -> str:
    return escape(_safe(value, fallback))


def build_report(
    job: dict[str, Any],
    output_path: Path,
    *,
    score: int,
    evaluator: str,
    comment: str,
) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    styles = getSampleStyleSheet()
    styles.add(
        ParagraphStyle(
            name="TitleLocal",
            parent=styles["Title"],
            fontName="Helvetica-Bold",
            fontSize=20,
            leading=23,
            textColor=colors.HexColor("#17324D"),
            alignment=TA_LEFT,
            spaceAfter=4 * mm,
        )
    )
    styles.add(
        ParagraphStyle(
            name="SectionLocal",
            parent=styles["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=11,
            leading=14,
            textColor=colors.HexColor("#17324D"),
            spaceBefore=4 * mm,
            spaceAfter=2 * mm,
        )
    )
    styles.add(
        ParagraphStyle(
            name="BodyLocal",
            parent=styles["BodyText"],
            fontName="Helvetica",
            fontSize=8.5,
            leading=11.5,
            textColor=colors.HexColor("#263642"),
        )
    )
    styles.add(
        ParagraphStyle(
            name="SmallLocal",
            parent=styles["BodyText"],
            fontName="Helvetica",
            fontSize=7.2,
            leading=9.5,
            textColor=colors.HexColor("#5A6872"),
        )
    )
    styles.add(
        ParagraphStyle(
            name="ScoreLocal",
            parent=styles["BodyText"],
            fontName="Helvetica-Bold",
            fontSize=13,
            leading=16,
            textColor=colors.white,
            alignment=TA_CENTER,
        )
    )

    document = BaseDocTemplate(
        str(output_path),
        pagesize=A4,
        leftMargin=17 * mm,
        rightMargin=17 * mm,
        topMargin=19 * mm,
        bottomMargin=16 * mm,
        title="TotalSegmentator - Strukturierter Ergebnisbericht",
        author="TotalSegmentator Lokal",
    )
    frame = Frame(document.leftMargin, document.bottomMargin, document.width, document.height, id="main")
    document.addPageTemplates(PageTemplate(id="report", frames=[frame], onPage=_page_decoration))

    source = job["source"]
    volume = job["volume"]
    segmentation = job.get("segmentation") or {}
    score_title, score_text = AI_RADS[score]
    story: list[Any] = [
        Paragraph("TotalSegmentator - Ergebnisbericht", styles["TitleLocal"]),
        Paragraph(
            "Lokale Segmentierung mit dokumentierter Qualitätsbewertung und physikalischer Volumetrie",
            styles["BodyLocal"],
        ),
        Spacer(1, 3 * mm),
    ]

    def meta_label(value: str) -> Paragraph:
        return Paragraph(f"<b>{value}</b>", styles["BodyLocal"])

    def meta_value(value: Any, *, small: bool = False) -> Paragraph:
        return Paragraph(_xml(value), styles["SmallLocal"] if small else styles["BodyLocal"])

    meta_data = [
        [meta_label("Fallkennung"), meta_value(source.get("patient_id")), meta_label("Modalität"), meta_value(source.get("modality"))],
        [meta_label("Serie"), meta_value(source.get("series_description")), meta_label("Schichten"), meta_value(source.get("instances"))],
        [meta_label("Studien-Datum"), meta_value(source.get("study_date")), meta_label("Erstellt"), meta_value(datetime.now().strftime("%d.%m.%Y %H:%M"))],
        [meta_label("Serien-UID"), meta_value(source.get("series_uid"), small=True), meta_label("Auftrag"), meta_value(job.get("id"), small=True)],
    ]
    meta_table = Table(meta_data, colWidths=[28 * mm, 62 * mm, 25 * mm, 61 * mm])
    meta_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F3F7F8")),
                ("TEXTCOLOR", (0, 0), (-1, -1), colors.HexColor("#263642")),
                ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
                ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                ("FONTNAME", (2, 0), (2, -1), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 7.5),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#D8E2E5")),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    story.extend([meta_table, Paragraph("AI-RADS-Bewertung", styles["SectionLocal"])])

    score_table = Table(
        [
            [
                Paragraph(f"AI-RADS {score}", styles["ScoreLocal"]),
                Paragraph(f"<b>{score_title}</b><br/>{score_text}", styles["BodyLocal"]),
            ]
        ],
        colWidths=[35 * mm, 141 * mm],
    )
    score_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (0, 0), SCORE_COLORS[score]),
                ("BACKGROUND", (1, 0), (1, 0), colors.HexColor("#F7F9F9")),
                ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#D8E2E5")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 7),
                ("RIGHTPADDING", (0, 0), (-1, -1), 7),
                ("TOPPADDING", (0, 0), (-1, -1), 8),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
            ]
        )
    )
    rating_details = [
        score_table,
        Spacer(1, 2 * mm),
        Paragraph(f"<b>Bewertet durch:</b> {_xml(evaluator)}", styles["BodyLocal"]),
        Paragraph(f"<b>Kommentar:</b> {_xml(comment, 'Kein Kommentar dokumentiert.')}", styles["BodyLocal"]),
        Paragraph(
            "Der AI-RADS-Score wurde manuell vergeben. Er bewertet die Zuverlässigkeit der KI-Ausgabe im Einzelfall und ist keine diagnostische Klassifikation.",
            styles["SmallLocal"],
        ),
    ]
    story.append(KeepTogether(rating_details))

    story.append(Paragraph("Maskenvolumina", styles["SectionLocal"]))
    volume_rows = [["Struktur", "Volumen (ml)", "Maskenvoxel", "Herkunft"]]
    for item in job.get("volumes", []):
        volume_rows.append(
            [
                Paragraph(_xml(item.get("display_name")), styles["BodyLocal"]),
                f"{float(item['volume_ml']):,.2f}".replace(",", "X").replace(".", ",").replace("X", "."),
                f"{int(item['voxel_count']):,}".replace(",", "."),
                Paragraph(_xml(item.get("source_file")), styles["SmallLocal"]),
            ]
        )
    volumes_table = Table(volume_rows, colWidths=[57 * mm, 28 * mm, 30 * mm, 61 * mm], repeatRows=1)
    volumes_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17324D")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
                ("FONTSIZE", (0, 0), (-1, -1), 7.5),
                ("ALIGN", (1, 1), (2, -1), "RIGHT"),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F5F8F8")]),
                ("LINEBELOW", (0, 0), (-1, -1), 0.25, colors.HexColor("#D8E2E5")),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    story.append(volumes_table)

    provenance = [
            Paragraph("Provenienz und Methode", styles["SectionLocal"]),
            Paragraph(
                f"<b>Eingabe:</b> lokale DICOM-Serie aus {_xml(source.get('root'))}; Auswahl über SeriesInstanceUID {_xml(source.get('series_uid'))}.",
                styles["BodyLocal"],
            ),
            Paragraph(
                f"<b>Geometrie:</b> kanonische LPS-Ausrichtung; Voxelabstand x/y/z = {', '.join(str(value) for value in volume.get('spacing_xyz_mm', []))} mm.",
                styles["BodyLocal"],
            ),
            Paragraph(
                f"<b>Segmentierung:</b> TotalSegmentator {_xml(segmentation.get('version'))}, Task {_xml(segmentation.get('task'))}, {_xml(segmentation.get('resolution'))}, Gerät {_xml(segmentation.get('device'))}. Verarbeitung lokal; keine Bildübertragung durch diese App.",
                styles["BodyLocal"],
            ),
            Paragraph(
                "<b>Volumetrie:</b> je Struktur Anzahl binärer Maskenvoxel multipliziert mit dem physikalischen Voxelvolumen; Umrechnung 1.000 mm³ = 1 ml. Die Werte wurden von dieser App aus den ausgegebenen NIfTI-Masken neu berechnet.",
                styles["BodyLocal"],
            ),
            Spacer(1, 3 * mm),
            Paragraph(
                "Referenz AI-RADS: Russe MF et al. AI-RADS: A Framework for Assessment of Artificial Intelligence Output in Radiology - Development and Multireader Evaluation. Invest Radiol. 2026. DOI: 10.1097/RLI.0000000000001272.",
                styles["SmallLocal"],
            ),
            Paragraph(
                "Hinweis: TotalSegmentator ist kein Medizinprodukt für die eigenständige klinische Befundung. Ergebnisse und Volumina müssen durch qualifiziertes medizinisches Personal am Originaldatensatz geprüft werden.",
                styles["SmallLocal"],
            ),
        ]
    story.append(KeepTogether(provenance))
    document.build(story)
    return output_path


def _page_decoration(canvas: Any, document: BaseDocTemplate) -> None:
    canvas.saveState()
    width, height = A4
    canvas.setFillColor(colors.HexColor("#31A58B"))
    canvas.rect(0, height - 7 * mm, width, 7 * mm, fill=1, stroke=0)
    canvas.setStrokeColor(colors.HexColor("#D8E2E5"))
    canvas.line(17 * mm, 12 * mm, width - 17 * mm, 12 * mm)
    canvas.setFont("Helvetica", 7)
    canvas.setFillColor(colors.HexColor("#6A7780"))
    canvas.drawString(17 * mm, 8 * mm, "TotalSegmentator Lokal - technischer Ergebnisbericht")
    canvas.drawRightString(width - 17 * mm, 8 * mm, f"Seite {document.page}")
    canvas.restoreState()
