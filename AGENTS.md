# Repository Guide

## Mission and scope

This public repository contains two Codex-generated radiology application source snapshots and explicitly marked portable editions. Keep source snapshots and portability edits separate.

## Hard constraints and safety boundaries

- Never add patient data, DICOM files, NIfTI volumes, masks, model weights, runtime jobs, logs, PIDs, event streams, caches, or secrets.
- Treat both applications as technical demonstrations, not medical devices.
- Do not silently change files below `original-output/`; only documented username redactions are allowed there.
- Keep TotalSegmentator processing local and retain all existing HTTP endpoint contracts.

## Data and evaluation policy

- Automated TotalSegmentator tests use synthetic DICOM data.
- Optional real-data integration tests require `TOTALSEG_TEST_DICOM` and must skip cleanly when it is unset.
- Never commit test datasets or derived clinical artifacts.

## Code-level quality bar

- Preserve reproducible dependency pins and config-driven paths.
- Run Node logic tests, Python tests, repository policy checks, and source-snapshot comparison when source directories are available.
- Update documentation whenever setup, environment variables, or endpoint behavior changes.

## Operational commands

- Bosniak test: `node portable-apps/bosniak-calculator/tests/bosniak.test.js`
- TotalSegmentator setup: `portable-apps/totalsegmentator/setup.ps1 -WithoutSegmenter`
- TotalSegmentator start: `portable-apps/totalsegmentator/start.ps1`
- Python tests: `portable-apps/totalsegmentator/.venv/Scripts/python.exe -m pytest -q portable-apps/totalsegmentator/tests`
- Repository policy check: `pwsh -File scripts/verify_repository.ps1`
- Snapshot comparison: `pwsh -File scripts/compare_originals.ps1`
