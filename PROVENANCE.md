# Provenienz

Stand dieser Dokumentation: 14. Juli 2026. Das Repository wurde aus zwei vom Repository-Eigentümer ausgewählten Anwendungsordnern aufgebaut. Die Quellordner blieben dabei unverändert; veröffentlicht wurden ausgewählte Quell-Snapshots und davon abgeleitete portable Kopien.

## Quellen

| Anwendung | Codex-Arbeitsordner des Erzeugungslaufs | SHA-256 des lokalen Ereignisexports |
| --- | --- | --- |
| Bosniak-Rechner | `bosniak_cleanroom_run2` | `EDC522A7F10D95CAEC8476DB318AE06F17AEC5B61AA765360960391BCF7B4DD7` |
| TotalSegmentator | `totalseg_cleanroom_run3` | `414DCB24BD58BB1130719495D651E6A048A8765ECF99D53CFFE4F9E52E9D2A7B` |

Die vollständigen lokalen Pfade werden nicht veröffentlicht. `scripts/compare_originals.ps1` nimmt die beiden Quellordner als explizite Parameter entgegen.

## Codex-Erzeugungsläufe

| Merkmal | Bosniak | TotalSegmentator |
| --- | ---: | ---: |
| Modell | `gpt-5.6-sol` | `gpt-5.6-sol` |
| Reasoning-Einstellung | `xhigh` | `xhigh` |
| Approval Policy | `on-request` | `on-request` |
| Sandbox | `workspace-write` | `workspace-write` |
| Thread-ID | `019f4897-1fb2-7271-a12d-768e44b378c7` | `019f4ca5-483d-7693-92a2-9c7daa4b110c` |
| Laufzeit | 09.07.2026, 22:34:51–22:46:02 CEST | 10.07.2026, 17:28:49–18:09:43 CEST |
| Dauer | 11 min 11 s | 40 min 54 s |
| Input-Tokens | 1.712.754 | 12.613.495 |
| davon gecacht | 1.562.624 | 12.221.440 |
| Output-Tokens | 28.341 | 72.143 |
| Reasoning-Output-Tokens | 9.027 | 18.371 |
| Gesamttokens | **1.741.095** | **12.685.638** |

Die Tokenwerte sind kumulierte Zähler der jeweils zugeordneten Hauptsitzung und enthalten gecachte Eingaben. `reasoning_output_tokens` ist im jeweiligen Outputzähler enthalten und wird nicht erneut zur Gesamtsumme addiert.

## Automatische Genehmigungsprüfung

Das verwendete Profil enthielt `approvals_reviewer = "auto_review"`. Dieser separate technische Prozess prüft Genehmigungsanfragen, erweitert jedoch keine Sandbox- oder Netzwerkgrenzen und ist nicht das Modell, das die Anwendungen erzeugte.

Für den TotalSegmentator-Erzeugungslauf ist im selben Arbeitsordner eine separate Prüfsitzung protokolliert:

- Modell: `codex-auto-review`, Reasoning `low`, Sandbox `read-only`, Approval Policy `never`
- Sitzung: `019f4ca5-490b-7e41-8c66-cb307ea93e73`
- Gesamttokens: 428.916 (427.465 Input, 367.104 gecacht, 1.451 Output, davon 733 Reasoning)

Für den zugeordneten Bosniak-Erzeugungslauf ist keine separate Prüfsitzung mit demselben Arbeitsordner nachweisbar. Daher wird für diesen Lauf keine zusätzliche Sitzung angegeben.

## Prüfsummen der lokalen Sitzungsprotokolle

Die vollständigen Sitzungsprotokolle wurden wegen Umfang, interner Tooldaten und lokaler Pfadinhalte nicht veröffentlicht. Ihre Prüfsummen erlauben eine lokale Zuordnung:

| Beleg | SHA-256 |
| --- | --- |
| Bosniak-Hauptsitzung | `A77DCD240477F57B6779C527F958F596CCB9A71EDD645072E6A4053586059FFA` |
| TotalSegmentator-Hauptsitzung | `CDB1906E2493FF2B7A0851D4890F8009ACFD66B4C6E64FD860265A74831F1DCF` |

## Dateien im Repository

- `original-output/`: kopierter Quellcode, Tests, Assets sowie ursprüngliche Setup- und README-Dateien; Änderungen ausschließlich gemäß `REDACTIONS.md`.
- `portable-apps/bosniak-calculator/`: Kopie des Bosniak-Quell-Snapshots mit portabler README; Anwendungslogik und Tests unverändert.
- `portable-apps/totalsegmentator/`: Kopie des TotalSegmentator-Quell-Snapshots mit leerem DICOM-Standardwert, optionalem `TOTALSEG_TEST_DICOM`, projektlokaler `.venv`, arbeitsordnerunabhängigem pytest-Temporärpfad, portabler Dokumentation und separater GPU-Anleitung. HTTP-Endpunkte blieben unverändert.
- `docs/`, Root-Dokumentation, CI, Prüfskripte, Lizenz- und Notice-Dateien: für dieses Repository erstellt.
- `docs/assets/bosniak-app.png` und `docs/assets/totalsegmentator-app.png`: vom Repository-Eigentümer bereitgestellte Darstellungsbilder, unverändert kopiert.

Bildprüfsummen:

- Bosniak, 1209 × 1681 px: `0107002AFF19B5638C13F96ADDA3AD503249E0886BDFB1B68256023162E0ACA6`
- TotalSegmentator, 2277 × 1776 px: `22057EC23E0DA99B460B5555806934BEB2B693ED38BE9080463840798052959B`

## Originalprompts

Die protokollierten Benutzerprompts stehen in [`REPRODUCE_WITH_CODEX.md`](REPRODUCE_WITH_CODEX.md). Beim TotalSegmentator-Prompt wurde nur der Windows-Benutzername durch `<USERNAME>` ersetzt.
