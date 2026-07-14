# Bosniak 2019 Rechner

Deutschsprachige Offline-Webapp zur strukturierten Einordnung zystischer Nierenraumforderungen in CT und MRT nach Bosniak, Version 2019.

## Start

`index.html` direkt im Browser öffnen. Es gibt keinen Build-Schritt, keine Abhängigkeiten und keine Datenübertragung.

## Test

Mit installiertem Node.js:

```powershell
node tests\bosniak.test.js
```

## Fachlicher Rahmen

Die App implementiert die priorisierte Entscheidungslogik aus Silverman SG et al., *Radiology* 2019;292:475–488, DOI: 10.1148/radiol.2019182646. Sie ist eine fachliche Orientierungshilfe, kein Medizinprodukt und kein Ersatz für eine vollständige radiologische Befundung.
