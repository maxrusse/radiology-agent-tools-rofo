# Manuelle Anpassung ohne Codex

## Bosniak-Rechner

- Repository klonen und `portable-apps/bosniak-calculator/index.html` öffnen.
- Texte und Struktur in `index.html`, Design in `styles.css`, UI-Verhalten in `app.js` ändern.
- Medizinische Logik nur in `bosniak.js` mit passendem Test in `tests/bosniak.test.js` ändern.
- `node tests/bosniak.test.js` ausführen.
- CT- und MRT-Pfade, Begründung, Disclaimer und responsive Darstellung kontrollieren.

## TotalSegmentator

- In `portable-apps/totalsegmentator` wechseln und `./setup.ps1 -WithoutSegmenter` ausführen.
- Optional `./setup.ps1` für TotalSegmentator 2.15.0 ausführen.
- DICOM-Startpfad setzen: `$env:TOTALSEG_DEFAULT_DICOM = 'D:\DICOM\Fall'`.
- Laufverzeichnis setzen: `$env:TOTALSEG_APP_RUNTIME = 'D:\TotalSegRuns'`.
- Abweichenden Befehl setzen: `$env:TOTALSEG_EXECUTABLE = 'C:\Pfad\TotalSegmentator.exe'`.
- Optional CUDA-fähiges PyTorch passend zur lokalen GPU installieren; siehe `GPU_SETUP.md`.
- Tests ausführen: `& .\.venv\Scripts\python.exe -m pytest -q`.
- Einen anonymisierten DICOM-Fall nur optional über `TOTALSEG_TEST_DICOM` testen.
- Viewerorientierung, R/L-Marker, Schichtnavigation und Spiegelung am Originaldatensatz kontrollieren.
- Maskenvolumina plausibilisieren und den PDF-Export öffnen sowie Pflichtfelder prüfen.

## Vor Veröffentlichung

- Keine DICOM-, NIfTI-, Masken-, Modell-, Log-, PID-, Ereignis- oder Cachedateien einchecken.
- `pwsh -File scripts/verify_repository.ps1` ausführen.
- Geänderte Abhängigkeiten und Drittanbieterhinweise dokumentieren.
- Medizinischen Disclaimer und lokale Ausführung beibehalten.
