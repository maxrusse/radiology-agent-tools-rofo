# Radiology Agent Tools

[Deutsche Fassung](README.md) · [Live demo](https://maxrusse.github.io/radiology-agent-tools-rofo/) · [Provenance](PROVENANCE.md)

Repository containing two Codex-generated radiology demonstration applications:

- a fully offline Bosniak v2019 calculator for CT and MRI;
- a locally hosted TotalSegmentator web application for DICOM selection, segmentation, viewing, volumes, AI-RADS documentation, and PDF reporting.

Both applications were created with **`gpt-5.6-sol` and `xhigh` reasoning effort**. The published source snapshots come from the two selected export directories.

> **Medical notice:** This software is a technical example, not an approved medical device, and must not be used for independent clinical decisions. Qualified medical professionals must verify all results against the original study.

## Two deliberately separate editions

| Area | Purpose | Changes |
| --- | --- | --- |
| [`original-output/`](original-output/) | Source snapshots of both applications | Only `Max` in absolute user paths was replaced by `<USERNAME>`; run artifacts and non-publishable data were excluded. |
| [`portable-apps/`](portable-apps/) | Ready-to-adapt editions | Project-local environment, configurable paths, cleanly skipped integration data, and portable documentation. |

Every redaction is documented in [`REDACTIONS.md`](REDACTIONS.md). [`original-output/SHA256SUMS.txt`](original-output/SHA256SUMS.txt) lists the SHA-256 checksums of the published snapshots.

## Applications

### Bosniak 2019 calculator

![Bosniak calculator](docs/assets/bosniak-app.png)

- [Open the GitHub Pages demo](https://maxrusse.github.io/radiology-agent-tools-rofo/bosniak/)
- Local use: open [`portable-apps/bosniak-calculator/index.html`](portable-apps/bosniak-calculator/index.html) directly in a browser
- Test: `node portable-apps/bosniak-calculator/tests/bosniak.test.js`

### TotalSegmentator Local

![TotalSegmentator web application](docs/assets/totalsegmentator-app.png)

The application keeps DICOM and segmentation data local. GitHub Pages therefore presents the interface only and links to the [local setup guide](portable-apps/totalsegmentator/README.md).

```powershell
Set-Location portable-apps\totalsegmentator
.\setup.ps1 -WithoutSegmenter
.\start.ps1
```

Install the optional stack in `requirements-segmentation.txt` for actual segmentation. CPU is the portable baseline; GPU notes are in [`MANUAL_ADAPTATION.md`](MANUAL_ADAPTATION.md).

## Reuse and adaptation

- [`REPRODUCE_WITH_CODEX.md`](REPRODUCE_WITH_CODEX.md): recreate from an empty folder with the original prompts and Codex profile
- [`ADAPT_WITH_CODEX.md`](ADAPT_WITH_CODEX.md): plain-language adaptation prompts
- [`MANUAL_ADAPTATION.md`](MANUAL_ADAPTATION.md): adapt without Codex
- [`PROVENANCE.md`](PROVENANCE.md): model, run, token, and change provenance
- [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md): third-party software and domain references

## Local validation

```powershell
node portable-apps\bosniak-calculator\tests\bosniak.test.js
pwsh -File scripts\verify_repository.ps1
pwsh -File scripts\compare_originals.ps1 -BosniakSource <path> -TotalSegSource <path>
```

Windows CI additionally runs Python tests using synthetic DICOM data. Real studies and model weights are not included.

## License

Repository-owned code is licensed under the [Apache License 2.0](LICENSE). Third-party components retain their respective licenses.
