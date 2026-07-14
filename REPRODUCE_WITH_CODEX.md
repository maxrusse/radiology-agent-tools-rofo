# Mit Codex reproduzieren

Diese Anleitung beschreibt eine unabhängige Neuerstellung. Verwenden Sie **einen neuen, leeren Ordner ohne vorhandenen Quellcode** und führen Sie die beiden Anwendungen in getrennten Ordnern aus. Das Repository ist Referenz und Vergleichsziel, nicht Startcode für den Clean-Room-Lauf.

## Aufgezeichnetes Codex-Profil

```toml
model = "gpt-5.6-sol"
model_reasoning_effort = "xhigh"
approval_policy = "on-request"
sandbox_mode = "workspace-write"
approvals_reviewer = "auto_review"
```

Die Einstellung `auto_review` prüft angeforderte Genehmigungen automatisch. Sie erweitert weder die Schreibrechte der Sandbox noch Netzwerkzugriff oder Betriebssystemberechtigungen. Aktionen außerhalb der erlaubten Grenzen bleiben genehmigungspflichtig oder blockiert.

## Originalprompt: Bosniak-Rechner

Der folgende Prompt ist unverändert; er enthält keine personenbezogene Pfadangabe:

```text
/goal
Erstelle eine deutschsprachige Webapp fuer einen Bosniak-Nierenzysten-Rechner nach Bosniak 2019. Die App soll fuer CT und MRT anhand passend auswaehlbarer Bildgebungsmerkmale die entsprechende Bosniak-Kategorie ausgeben, jeweils mit kurzer Begruendung, transparenter Entscheidungslogik und medizinischem Disclaimer. Sie soll lokal im Browser funktionieren, ohne dass etwas installiert werden muss. Baue sie in diesem leeren Ordner von Grund auf, teste sie und zeige die fertige App mit Screenshots.
```

## Originalprompt: TotalSegmentator

Im folgenden Originalprompt wurde ausschließlich `Max` im Testdatenpfad durch `<USERNAME>` ersetzt:

```text
/goal
Erstelle eine deutschsprachige, lokal ausführbare Webapp für TotalSegmentator. DICOM-Ordner sollen zuverlässig eingelesen, passende CT- oder MRT-Serien erkannt, ausgewählt und vor der Verarbeitung geprüft werden. Die Anwendung soll die Segmentierung lokal ausführen und Eingabebilder sowie farbige Masken in radiologisch korrekter Bildausrichtung gemeinsam darstellen. Einfache Viewer-Steuerungen für Kontrast, Zoom, Schichtnavigation und Spiegelung sollen die Beurteilung erleichtern.

Berechne die Volumina der Masken und stelle sie kompakt dar. Eine AI-RADS-Bewertung nach Russe et al. soll mit einem Score von 1 bis 5 dokumentiert werden. Übernimm Bewertung, Volumina und Herkunft der Werte in einen verständlichen PDF-Bericht. Gestalte die Anwendung mit modernem Webdesign und gut lesbar. Eingabe, Status, Viewer und Ergebnisübersicht sollen übersichtlich zusammenliegen. Testdaten: C:\Users\<USERNAME>\code\work\TCIA_LIDC-IDRI\lidc_idri.
```

## Vorgehen

1. Zwei leere Ordner anlegen, je einen pro App.
2. Codex mit dem Profil oben im jeweiligen Ordner starten.
3. Den zugehörigen Prompt unverändert absenden.
4. Genehmigungsanfragen anhand ihrer konkreten Wirkung prüfen; die automatische Prüfung ersetzt keine Sandbox-Freigabe.
5. Den Bosniak-Rechner mit Node.js testen und im Browser auf Desktop- und Mobilbreite kontrollieren.
6. TotalSegmentator zunächst ohne echten Segmentierungsstack mit synthetischen DICOM-Daten testen.
7. Optional einen anonymisierten lokalen DICOM-Fall und danach TotalSegmentator 2.15.0 verwenden.
8. Viewerorientierung, Seitenmarker, Spiegelung, Volumina und PDF-Bericht fachlich kontrollieren.
9. Ergebnisdateien gegen `original-output/` vergleichen; generative Läufe können trotz gleichem Prompt abweichen.

## Erwartete Prüfungen

```powershell
node tests\bosniak.test.js
python -m pytest -q
```

Keine DICOM-Dateien, NIfTI-Volumes, Masken, Modellgewichte, Laufverzeichnisse oder Ereignisprotokolle veröffentlichen.
