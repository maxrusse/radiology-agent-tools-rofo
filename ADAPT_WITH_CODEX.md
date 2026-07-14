# Mit Codex anpassen

Für Anpassungen muss kein neuer Clean-Room-Lauf gestartet werden. Repository klonen, den Ordner der gewünschten portablen App öffnen und das Ziel in Alltagssprache beschreiben. Bitten Sie Codex ausdrücklich, bestehende Tests auszuführen und medizinische Logikänderungen mit Regressionstests abzusichern.

## Lokale Pfade und Infrastruktur

```text
Passe die portable TotalSegmentator-App an unsere Windows-Arbeitsplätze an. Verwende keine fest codierten Benutzerpfade. Dokumentiere TOTALSEG_DEFAULT_DICOM, TOTALSEG_APP_RUNTIME und TOTALSEG_EXECUTABLE mit Beispielwerten, ändere keine HTTP-Endpunkte und führe die Tests aus.
```

## Klinikbranding

```text
Passe Farben, Typografie und Kopfzeile an unser Klinikdesign an. Lasse medizinische Disclaimer, Provenienzangaben und Bedienlogik unverändert. Prüfe Desktop- und Mobilansicht und dokumentiere die geänderten Dateien.
```

## Eingaben und Validierung

```text
Erweitere die Eingabeprüfung um [konkrete Regel]. Erkläre Fehlermeldungen auf Deutsch, sende keine Daten nach außen und ergänze Tests für gültige, ungültige und fehlende Werte.
```

## Berichte

```text
Ergänze den PDF-Bericht um [Feld]. Bewahre Study-/Series-Provenienz, Volumenberechnung, AI-RADS-Herkunft und Disclaimer. Prüfe anschließend programmatisch, dass der Export öffnet und alle Pflichtfelder enthält.
```

## Bosniak-Logik

```text
Ändere [konkretes Verhalten] im Bosniak-Rechner. Zeige zuerst, welche Regel in bosniak.js betroffen ist, belege die medizinische Quelle und füge vor der Änderung einen Regressionstest hinzu. Ändere keine unabhängigen Regeln.
```

## Testauftrag

```text
Prüfe diese App vollständig, ohne reale Patientendaten zu erzeugen oder zu kopieren. Führe vorhandene Tests aus, verwende für DICOM ausschließlich synthetische Daten, suche nach personenbezogenen Pfaden und großen Laufartefakten und fasse die Evidenz knapp zusammen.
```

Bei klinik- oder gerätespezifischen Änderungen bleiben lokale Datenschutz-, Medizinprodukte- und IT-Sicherheitsvorgaben maßgeblich.
