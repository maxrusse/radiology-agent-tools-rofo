# Optionale GPU-Einrichtung

Die portable Standardinstallation setzt keine bestimmte GPU voraus. Installieren und testen Sie zuerst die CPU-orientierte Fassung. CUDA-fähiges PyTorch sollte anschließend passend zu Betriebssystem, Treiber und lokaler GPU separat installiert werden.

## Verwendete Referenzumgebung

- CUDA: 12.8
- PyTorch: 2.10.0
- torchvision: 0.25.0
- TotalSegmentator: 2.15.0

Diese Kombination dokumentiert die tatsächlich verwendete Referenzumgebung; sie ist keine universelle Installationsvorgabe.

## Beispiel für dieselbe CUDA-Paketlinie

```powershell
& .\.venv\Scripts\python.exe -m pip install --index-url https://download.pytorch.org/whl/cu128 torch==2.10.0 torchvision==0.25.0
```

Vor einer Installation die für das lokale System empfohlene Kombination auf der [offiziellen PyTorch-Installationsseite](https://pytorch.org/get-started/locally/) prüfen. Danach:

```powershell
& .\.venv\Scripts\python.exe -c "import torch; print(torch.__version__); print(torch.cuda.is_available())"
```

Nur wenn `torch.cuda.is_available()` wahr ergibt, in der App GPU auswählen. Segmentierungsergebnisse und Viewerorientierung bleiben unabhängig vom Rechengerät fachlich zu kontrollieren.
