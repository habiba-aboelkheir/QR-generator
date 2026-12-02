# QR-generator
# SnapQR — Cosmos UI

A dark-mode QR Code Generator desktop application built with Python (`tkinter`, `qrcode`, and `Pillow`), featuring **Cosmos UI** styling and instant **EN / AR** language switching.

## Features

- Generate QR codes from links or text with live preview.
- Switch between four Cosmos color presets (*Sky Glow*, *Deep Cobalt*, *Ice Cyan*, *Midnight Slate*).
- Export generated QR codes directly as `PNG` images.
- Toggle interface labels and input alignment between English (`EN`) and Arabic (`AR`).

## Project Structure

- `main.py` — Desktop GUI application (`CosmosQRApp`) and language switcher.
- `qr_logic.py` — QR generation and `PNG` saving helpers (`create_qr_image`, `save_qr_image`).

## Setup & Run

Install the required packages:

```bash
pip install qrcode pillow
