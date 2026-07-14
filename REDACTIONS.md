# Redaktionen und Ausschlüsse

`original-output/` enthält die Quell-Snapshots der beiden Anwendungen ohne personenbezogene Pfade, Laufartefakte oder medizinische Bilddaten.

## Textliche Ersetzungen

Es wurde ausschließlich der Benutzername `Max` innerhalb absoluter Windows-Pfade durch `<USERNAME>` ersetzt.

| Snapshot-Datei | Ersetzte Stelle |
| --- | --- |
| `original-output/totalsegmentator/app/config.py` | DICOM-Standardpfad |
| `original-output/totalsegmentator/tests/test_lidc_integration.py` | lokaler LIDC-Testfall |
| `original-output/totalsegmentator/README.md` | Arbeitsordner und LIDC-Beispielpfad |
| `original-output/totalsegmentator/prompt.txt` | Testdatenpfad im Originalprompt |

Im veröffentlichten Bosniak-Snapshot war keine entsprechende Ersetzung erforderlich.

## Bewusst ausgeschlossene Quelldateien und Verzeichnisse

- `.git/` und `.agents/`
- Ereignisexporte, Standardfehlerausgaben, PID-Dateien und gespeicherte Abschlussnachrichten
- `.runtime/`, `.pytest_cache/`, `__pycache__/`
- DICOM-, NIfTI- und Maskendaten
- Modellgewichte und Checkpoints
- temporäre Ausgaben, Jobverzeichnisse, Berichte und sonstige Laufartefakte

Repositoryweit blockiert die Prüfung insbesondere: `*.dcm`, `*.nii`, `*.nii.gz`, `*.pt`, `*.pth`, `*.ckpt`, Logs, PID-Dateien, Ereignisexports und Dateien oberhalb der festgelegten Größenobergrenze.

## Warum Ereignisdateien nicht veröffentlicht werden

Die `events.jsonl`-Dateien sind Laufprotokolle, keine Anwendungsquellen. Sie enthalten interne Toolausgaben, Befehle und lokale Pfade. Für die Provenienz werden stattdessen Modell-, Zeit- und Tokenmetadaten sowie SHA-256-Prüfsummen dokumentiert.

## Verifikation

`scripts/compare_originals.ps1` vergleicht die veröffentlichten Snapshots gegen zwei explizit angegebene lokale Quellordner. Es normalisiert dabei ausschließlich die vier oben dokumentierten Benutzernamen-Ersetzungen und ignoriert ausschließlich die ausgeschlossenen Pfade. Jede weitere Abweichung führt zum Fehler.

`scripts/verify_repository.ps1` sucht zusätzlich nach dem nicht redigierten Benutzerpfad, ausgeschlossenen Dateitypen, Laufartefakten, verdächtigen Geheimnissen und zu großen Dateien.
