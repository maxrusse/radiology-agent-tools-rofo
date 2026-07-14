# TotalSegmentator Lokal

Deutschsprachige lokale Webanwendung zum Prüfen und Auswählen von CT-/MRT-DICOM-Serien, Ausführen von TotalSegmentator, Überlagern der Masken, Berechnen der Maskenvolumina und Erstellen eines PDF-Berichts mit manueller AI-RADS-Bewertung.

## Voraussetzungen

- Windows mit Python 3.10 oder neuer
- Für die Segmentierung ausreichend RAM; eine NVIDIA-GPU ist optional
- Beim ersten Segmentierungslauf Internetzugang zum Herunterladen der TotalSegmentator-Modellgewichte

## Installation

```powershell
Set-Location C:\Users\<USERNAME>\code\work\AIforAI_Rofo\totalseg_cleanroom_run3
.\setup.ps1
```

Nur das Web- und DICOM-Backend ohne den großen Segmentierungs-Stack installieren:

```powershell
.\setup.ps1 -WithoutSegmenter
```

Ein vorhandenes TotalSegmentator kann alternativ über `TOTALSEG_EXECUTABLE` eingebunden werden:

```powershell
$env:TOTALSEG_EXECUTABLE = 'C:\Pfad\zur\TotalSegmentator.exe'
```

## Start

```powershell
.\start.ps1
```

Danach ist die App ausschließlich lokal unter `http://127.0.0.1:8765` erreichbar. Ein anderer Port kann mit `.\start.ps1 -Port 8877` gewählt werden.

## Arbeitsablauf

1. Patienten- oder Studienordner eintragen und einlesen.
2. Empfohlene CT-/MRT-Serie samt Vorprüfung kontrollieren und auswählen.
3. Schnellmodus und Rechengerät festlegen, dann Segmentierung starten.
4. Masken im axialen Viewer prüfen, Volumina kontrollieren und AI-RADS 1-5 manuell vergeben.
5. PDF-Bericht erzeugen.

Der Viewer kanonisiert die Geometrie als LPS. In der axialen Standardansicht liegt die Patientenseite rechts links im Bild und die Patientenseite links rechts im Bild. Bei horizontaler Spiegelung werden die Seitenmarker mitgespiegelt.

## Daten und Provenienz

- Bilddaten werden von dieser App nicht hochgeladen.
- TotalSegmentator wird als lokaler Prozess mit der ausgewählten NIfTI-Serie aufgerufen.
- Volumina werden unabhängig aus jeder Ausgabemaske als `Maskenvoxel x Voxelvolumen / 1000` in ml berechnet.
- Der Bericht nennt Eingabepfad, Study-/Series-UID, Segmentierungsoptionen, Maskendatei und Berechnungsmethode.
- AI-RADS wird nicht automatisch abgeleitet, sondern von der beurteilenden Person dokumentiert.

## Prüfung mit LIDC-IDRI

Als voreingestellter Testfall wird verwendet:

```text
C:\Users\<USERNAME>\code\work\TCIA_LIDC-IDRI\lidc_idri\LIDC-IDRI-0001
```

Der gesamte LIDC-Wurzelordner enthält über 1.000 Fälle. Zum Schutz vor versehentlich sehr langen Scans begrenzt die App einen Einlesevorgang standardmäßig auf 20.000 mögliche DICOM-Dateien und bietet bei Überschreitung direkte Unterordner zur Auswahl an. Das Limit kann mit `TOTALSEG_MAX_SCAN_FILES` geändert werden.

## Tests

```powershell
& ..\totalseg_cleanroom_run3_venv\Scripts\python.exe -m pytest -q
```

## Medizinischer Hinweis

TotalSegmentator ist laut [offizieller Projektdokumentation](https://github.com/wasserth/TotalSegmentator) kein Medizinprodukt zur eigenständigen klinischen Verwendung. Segmentierungen, Volumina und AI-RADS-Einstufung müssen am Originaldatensatz durch qualifiziertes medizinisches Personal geprüft werden.

AI-RADS-Referenz: Russe MF et al. *AI-RADS: A Framework for Assessment of Artificial Intelligence Output in Radiology - Development and Multireader Evaluation*. Investigative Radiology. 2026. DOI: [10.1097/RLI.0000000000001272](https://doi.org/10.1097/RLI.0000000000001272).
