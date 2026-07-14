# Third-Party Notices

This repository contains application code that integrates or depends on third-party software. The repository's Apache-2.0 license does not replace the licenses of those projects, their dependencies, downloaded model weights, or external datasets.

## TotalSegmentator

- Project: [wasserth/TotalSegmentator](https://github.com/wasserth/TotalSegmentator)
- Reference version: `2.15.0`
- License: [Apache License 2.0](https://github.com/wasserth/TotalSegmentator/blob/master/LICENSE)
- The application invokes TotalSegmentator locally; model weights are downloaded separately and are not redistributed here.
- Some TotalSegmentator tasks may have additional licensing requirements. Consult the upstream documentation for the selected task and use case.

Suggested upstream citation: Wasserthal J et al. *TotalSegmentator: Robust Segmentation of 104 Anatomic Structures in CT Images*. *Radiology: Artificial Intelligence*. 2023;5(5):e230024. DOI: [10.1148/ryai.230024](https://doi.org/10.1148/ryai.230024).

## PyTorch and torchvision

- Projects: [pytorch/pytorch](https://github.com/pytorch/pytorch), [pytorch/vision](https://github.com/pytorch/vision)
- Historical reference versions: PyTorch `2.10.0`, torchvision `0.25.0`
- License: BSD-style licenses; see each upstream distribution's `LICENSE` and `NOTICE` files.
- Neither binaries nor model weights are committed to this repository.

## Python runtime dependencies

The portable TotalSegmentator app pins FastAPI, HTTPX, NiBabel, NumPy, Pillow, pydicom, PyMuPDF, pypdf, pytest, python-multipart, ReportLab, SimpleITK, and Uvicorn. These packages retain their own licenses and notices. Installation from `requirements.txt` does not transfer their copyright to this repository.

## Fachliche Referenzen / domain references

- Silverman SG et al. *Bosniak Classification of Cystic Renal Masses, Version 2019: An Update Proposal and Needs Assessment*. *Radiology*. 2019;292:475–488. DOI: [10.1148/radiol.2019182646](https://doi.org/10.1148/radiol.2019182646).
- Russe MF et al. *AI-RADS: A Framework for Assessment of Artificial Intelligence Output in Radiology – Development and Multireader Evaluation*. *Investigative Radiology*. 2026. DOI: [10.1097/RLI.0000000000001272](https://doi.org/10.1097/RLI.0000000000001272).

References are cited for scientific context. No article text, figures, or datasets are redistributed.

## Images

- `assets/kidney-source.png` and the derived `assets/kidney.png` in the Bosniak app were generated with an OpenAI image-generation system during the original Codex run. They are included as part of this technical example; no external medical image or patient data was used.
- `docs/assets/bosniak-app.png` and `docs/assets/totalsegmentator-app.png` were supplied by the repository creator as application screenshots and are redistributed with this repository.

## Medical and data notice

No DICOM files, NIfTI files, segmentations, reports, model weights, or patient datasets are included. Users are responsible for lawful data handling, licenses of separately downloaded components, and local clinical validation.
