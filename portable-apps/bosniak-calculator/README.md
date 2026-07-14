# Bosniak-2019-Rechner – portable Fassung

Deutschsprachige Offline-Webapp zur strukturierten Einordnung zystischer Nierenraumforderungen in CT und MRT nach Bosniak, Version 2019.

## Start

`index.html` direkt in einem aktuellen Browser öffnen. Es gibt keinen Build-Schritt, keine Abhängigkeiten, keinen Server und keine Datenübertragung.

Alternativ steht dieselbe Fassung als [GitHub-Pages-Demo](https://maxrusse.github.io/radiology-agent-tools-rofo/bosniak/) bereit.

## Test

Mit installiertem Node.js:

```powershell
node tests\bosniak.test.js
```

## Anpassung

- Inhalt und Formular: `index.html`
- Darstellung: `styles.css`
- Oberflächenzustand: `app.js`
- Fachliche Entscheidungslogik: `bosniak.js`
- Regressionstests: `tests/bosniak.test.js`

Änderungen an `bosniak.js` sollten immer durch neue oder angepasste Tests abgedeckt werden.

## Fachlicher Rahmen

Die App implementiert eine priorisierte Entscheidungslogik nach Silverman SG et al., *Radiology* 2019;292:475–488, DOI: [10.1148/radiol.2019182646](https://doi.org/10.1148/radiol.2019182646). Sie ist eine technische Orientierungshilfe, kein Medizinprodukt und kein Ersatz für eine vollständige radiologische Befundung.

