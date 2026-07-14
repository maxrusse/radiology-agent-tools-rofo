# Radiology Agent Tools

[English version](README.en.md) · [Live-Demo](https://maxrusse.github.io/radiology-agent-tools-rofo/) · [Provenienz](PROVENANCE.md)

Repository mit zwei durch Codex erzeugten radiologischen Beispielanwendungen:

- ein vollständig offline ausführbarer Bosniak-v2019-Rechner für CT und MRT;
- eine lokal ausführbare TotalSegmentator-Webanwendung für DICOM-Auswahl, Segmentierung, Viewer, Volumina, AI-RADS-Dokumentation und PDF-Bericht.

Beide Anwendungen wurden mit **`gpt-5.6-sol` und Reasoning-Einstellung `xhigh`** erstellt. Die veröffentlichten Quell-Snapshots stammen aus den beiden ausgewählten Exportordnern.

> **Medizinischer Hinweis:** Diese Software ist ein technisches Beispiel, kein zugelassenes Medizinprodukt und nicht für eine eigenständige klinische Entscheidung bestimmt. Ergebnisse müssen am Originaldatensatz durch qualifiziertes medizinisches Personal geprüft werden.

## Zwei klar getrennte Fassungen

| Bereich | Zweck | Änderungsumfang |
| --- | --- | --- |
| [`original-output/`](original-output/) | Quell-Snapshots der beiden Anwendungen | Nur `Max` in absoluten Benutzerpfaden wurde durch `<USERNAME>` ersetzt; Laufartefakte und nicht veröffentlichbare Daten wurden ausgeschlossen. |
| [`portable-apps/`](portable-apps/) | Direkt anpassbare Fassung | Projektlokale Umgebung, konfigurierbare Pfade, überspringbare Integrationstests und portable Dokumentation. |

Alle Redaktionen stehen in [`REDACTIONS.md`](REDACTIONS.md). [`original-output/SHA256SUMS.txt`](original-output/SHA256SUMS.txt) enthält die SHA-256-Prüfsummen der veröffentlichten Snapshots.

## Anwendungen

### Bosniak-2019-Rechner

![Bosniak-Rechner](docs/assets/bosniak-app.png)

- [Live auf GitHub Pages öffnen](https://maxrusse.github.io/radiology-agent-tools-rofo/bosniak/)
- Lokal: [`portable-apps/bosniak-calculator/index.html`](portable-apps/bosniak-calculator/index.html) direkt im Browser öffnen
- Test: `node portable-apps/bosniak-calculator/tests/bosniak.test.js`

### TotalSegmentator Lokal

![TotalSegmentator-Webapp](docs/assets/totalsegmentator-app.png)

Die Anwendung verarbeitet DICOM- und Segmentierungsdaten ausschließlich lokal. GitHub Pages zeigt deshalb nur die Oberfläche und verweist auf die [lokale Anleitung](portable-apps/totalsegmentator/README.md).

```powershell
Set-Location portable-apps\totalsegmentator
.\setup.ps1 -WithoutSegmenter
.\start.ps1
```

Für eine echte Segmentierung anschließend den optionalen Stack aus `requirements-segmentation.txt` installieren. CPU ist die portable Grundannahme; GPU-Details stehen in [`MANUAL_ADAPTATION.md`](MANUAL_ADAPTATION.md).

## Nachnutzung

- [`REPRODUCE_WITH_CODEX.md`](REPRODUCE_WITH_CODEX.md): Neuaufbau aus einem leeren Ordner mit Originalprompts und Codex-Profil
- [`ADAPT_WITH_CODEX.md`](ADAPT_WITH_CODEX.md): Änderungsvorlagen in Alltagssprache
- [`MANUAL_ADAPTATION.md`](MANUAL_ADAPTATION.md): Anpassung ohne Codex
- [`PROVENANCE.md`](PROVENANCE.md): Modell-, Lauf-, Token- und Änderungsprovenienz
- [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md): Drittanbieter und Fachreferenzen

## Lokale Qualitätsprüfung

```powershell
node portable-apps\bosniak-calculator\tests\bosniak.test.js
pwsh -File scripts\verify_repository.ps1
pwsh -File scripts\compare_originals.ps1 -BosniakSource <Pfad> -TotalSegSource <Pfad>
```

Die Windows-CI führt zusätzlich die Python-Tests mit synthetischen DICOM-Daten aus. Reale Testdaten und Modellgewichte sind nicht Bestandteil des Repositorys.

## Lizenz

Repository-eigener Code: [Apache License 2.0](LICENSE). Drittanbieterkomponenten behalten ihre jeweiligen Lizenzen.
