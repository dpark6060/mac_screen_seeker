# Mac Screen Seeker

Real-time screen text detection and highlighting tool for macOS.

## Installation

1. Install Tesseract OCR:
```bash
brew install tesseract
```

2. Create virtual environment and install dependencies:
```bash
uv venv
source .venv/bin/activate
uv pip install -e .
```

## Usage

```bash
python main.py
```

## Features

- Select any screen region to monitor
- Real-time OCR text detection
- Search for custom text strings
- Visual highlighting of detected text
- Adjustable refresh rate
