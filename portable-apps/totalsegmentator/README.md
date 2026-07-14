# TotalSegmentator Lokal – portable Fassung

Deutschsprachige lokale Webanwendung zum Prüfen und Auswählen von CT-/MRT-DICOM-Serien, Ausführen von TotalSegmentator, Überlagern der Masken, Berechnen von Maskenvolumina und Erstellen eines PDF-Berichts mit manueller AI-RADS-Bewertung.

## Voraussetzungen

- Windows und Python 3.10 oder neuer; die CI prüft Python 3.12
- Ausreichend RAM und freier Speicherplatz
- Internetzugang nur für Installation und erstmaligen Download der Modellgewichte
- Optional eine kompatible NVIDIA-GPU; die portable Grundinstallation ist CPU-orientiert

Patientendaten werden von der Anwendung nicht hochgeladen.

## Installation

PowerShell im App-Ordner öffnen:

```powershell
.\setup.ps1
```

Das Skript legt ausschließlich die projektlokale `.venv` an, installiert die Basisabhängigkeiten aus `requirements.txt` und anschließend `TotalSegmentator==2.15.0` aus `requirements-segmentation.txt`.

Nur Web-, DICOM-, Viewer-, Bericht- und Testabhängigkeiten installieren:

```powershell
.\setup.ps1 -WithoutSegmenter
```

Ein vorhandenes TotalSegmentator kann alternativ eingebunden werden:

```powershell
$env:TOTALSEG_EXECUTABLE = 'C:\Pfad\zur\TotalSegmentator.exe'
```

## Konfiguration und Start

Es ist kein DICOM-Pfad fest hinterlegt. Optional vor dem Start setzen:

```powershell
$env:TOTALSEG_DEFAULT_DICOM = 'D:\DICOM\Beispielfall'
$env:TOTALSEG_APP_RUNTIME = 'D:\TotalSegRuns'
.\start.ps1
```

Danach ist die App ausschließlich lokal unter `http://127.0.0.1:8765` erreichbar. Einen anderen Port wählen Sie mit `./start.ps1 -Port 8877`.

Weitere Variablen:

| Variable | Zweck |
| --- | --- |
| `TOTALSEG_DEFAULT_DICOM` | Optionaler Startwert des DICOM-Eingabefelds |
| `TOTALSEG_TEST_DICOM` | Optionaler realer Testfall für den überspringbaren Integrationstest |
| `TOTALSEG_APP_RUNTIME` | Laufverzeichnis; Standard ist `.runtime` im App-Ordner |
| `TOTALSEG_EXECUTABLE` | Abweichender TotalSegmentator-Befehl |
| `TOTALSEG_MAX_SCAN_FILES` | Scanlimit; Standard `20000` |

## Arbeitsablauf

1. Patienten- oder Studienordner eintragen und einlesen.
2. Empfohlene CT-/MRT-Serie samt Vorprüfung kontrollieren und auswählen.
3. Schnellmodus und Rechengerät festlegen, dann Segmentierung starten.
4. Masken im axialen Viewer prüfen, Volumina kontrollieren und AI-RADS 1–5 manuell vergeben.
5. PDF-Bericht erzeugen und Export inhaltlich prüfen.

Der Viewer kanonisiert die Geometrie als LPS. In axialer Standardansicht liegt die Patientenseite rechts links im Bild und die Patientenseite links rechts im Bild. Bei horizontaler Spiegelung werden die Seitenmarker mitgespiegelt.

## Tests

Die normalen Tests erzeugen synthetische DICOM-Daten und benötigen weder reale Patientendaten noch Modellgewichte:

```powershell
& .\.venv\Scripts\python.exe -m pytest -q
```

Optionaler realer Integrationstest:

```powershell
$env:TOTALSEG_TEST_DICOM = 'D:\DICOM\anonymisierter-testfall'
& .\.venv\Scripts\python.exe -m pytest -q tests\test_lidc_integration.py
```

Ohne `TOTALSEG_TEST_DICOM` wird dieser Test sauber übersprungen.

## GPU

Die historische Referenzumgebung und Hinweise zur separaten CUDA-Installation stehen in [`GPU_SETUP.md`](GPU_SETUP.md). Eine universelle GPU-Konfiguration wird bewusst nicht erzwungen.

## Daten- und Ergebnisprovenienz

- TotalSegmentator läuft als lokaler Prozess mit der ausgewählten NIfTI-Serie.
- Volumina werden unabhängig aus jeder Maske als `Maskenvoxel × Voxelvolumen / 1000` in ml berechnet.
- Der Bericht nennt Eingabepfad, Study-/Series-UID, Segmentierungsoptionen, Maskendatei und Berechnungsmethode.
- AI-RADS wird nicht automatisch abgeleitet, sondern von der beurteilenden Person dokumentiert.

## Medizinischer Hinweis

TotalSegmentator ist laut [offizieller Projektdokumentation](https://github.com/wasserth/TotalSegmentator) kein Medizinprodukt zur eigenständigen klinischen Verwendung. Segmentierungen, Volumina und AI-RADS-Einstufung müssen am Originaldatensatz durch qualifiziertes medizinisches Personal geprüft werden.

AI-RADS-Referenz: Russe MF et al. *AI-RADS: A Framework for Assessment of Artificial Intelligence Output in Radiology – Development and Multireader Evaluation*. *Investigative Radiology*. 2026. DOI: [10.1097/RLI.0000000000001272](https://doi.org/10.1097/RLI.0000000000001272).
