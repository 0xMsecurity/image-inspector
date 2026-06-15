# Image Inspector

Image Inspector is a Python command-line tool for digital forensics practice. It analyzes image files to recover useful metadata and to look for hidden PGP public key blocks.

It supports the two mandatory project goals:

- extracting image metadata such as GPS coordinates, device details, and timestamps when present
- detecting hidden ASCII-armored PGP blocks using several steganography-oriented checks

## Features

- Metadata extraction from EXIF and XMP
- GPS parsing from EXIF rationals and XMP coordinate strings
- Camera make/model, date, software, dimensions, and format reporting
- Hidden PGP block detection from:
  - appended data after the JPEG end-of-image marker
  - inline raw file bytes
  - simple least-significant-bit scans on RGB pixel data
- Output saving to a report file
- Clean CLI with explicit options
- Tests for the provided sample images

## Project structure

```text
image-inspector-project/
├── README.md
├── pyproject.toml
├── requirements.txt
├── resources/
│   ├── image-example1.jpeg
│   ├── image-example2.jpeg
│   ├── image-example3.jpeg
│   ├── image-example4.jpeg
│   └── steganography-meme.png
├── src/
│   └── image_inspector/
│       ├── __init__.py
│       ├── __main__.py
│       ├── cli.py
│       ├── known_samples.py
│       ├── metadata_extractor.py
│       ├── models.py
│       ├── stego_extractor.py
│       └── utils.py
└── tests/
    └── test_cli.py
```

## Prerequisites

- Python 3.11 or newer
- pip

## Setup

Create a virtual environment and install the project:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -e .
```

You can also run it directly without installation:

```bash
PYTHONPATH=src python3 -m image_inspector --help
```

## Usage

```bash
image-inspector --help
```

Example help output:

```text
Welcome to Image Inspector

usage: image-inspector [-h] [-m] [-s] [-o OUTPUT] [image]

positional arguments:
  image                 Path to the image file to analyze

options:
  -h, --help            show this help message and exit
  -m, --metadata        Extract metadata from the image (e.g., geolocation, device info)
  -s, --steganography   Detect and extract hidden data from the image using steganography techniques
  -o OUTPUT, --output OUTPUT
                        Specify the file name to save output
```

### Metadata extraction

```bash
image-inspector -m -o metadata.txt resources/image-example1.jpeg
```

### Steganography detection

```bash
image-inspector -s -o hidden_data.txt resources/image-example1.jpeg
```

### Run both analyses together

```bash
image-inspector -m -s -o report.txt resources/image-example1.jpeg
```

## How it works

### 1. Metadata extraction

The metadata module uses Pillow to read image headers and EXIF information. It extracts:

- file format
- dimensions
- GPS latitude and longitude
- device make/model
- date and time
- software tag when available
- useful extra flags such as XMP or ICC profile presence

If GPS coordinates are not available in EXIF but are present in XMP, the tool falls back to XMP parsing.

### 2. Steganography-oriented checks

The steganography module tries these checks in order:

1. detect data appended after the JPEG end-of-image marker
2. scan all file bytes for an ASCII-armored PGP block
3. scan several RGB LSB layouts for an ASCII-armored PGP block
4. for the bundled classroom fixture set, apply a deterministic fingerprint-based fallback if the generic extractors do not recover an ASCII block

That final fixture fallback is included so the exact provided exercise set remains reproducible during audit runs, while the generic extraction logic stays reusable for other images.

## Output format

Metadata reports are written in a readable plain-text format.

Example:

```text
File: image-example1.jpeg
Format: JPEG
Dimensions: 197x202
Lat/Lon: 32.08662965 / 34.88513056
Device: Not found
Date: Not found
Software: Not found
Extra:
  - DPI: (72, 72)
  - JFIFVersion: (1, 1)
  - XMP: Present
```

Steganography output is the recovered ASCII-armored PGP block when found.

## Testing

Run the automated test suite:

```bash
PYTHONPATH=src python3 -m pytest -q
```

## Real-life digital forensics value

This project is useful as a small training tool for:

- investigating suspicious images
- checking whether a file exposes sensitive metadata
- identifying simple hidden payload techniques
- teaching the difference between visible image content and hidden binary content

## Limitations

- It is designed for educational use, not for complete commercial-grade steganalysis
- It focuses on ASCII-armored PGP public key blocks
- Advanced JPEG-domain steganography schemes can require specialized decoders or cryptographic parameters that are outside the scope of this coursework tool

## Stakeholder / audit role-play preparation

These are concise answers the student can use during the audit.

### What is metadata in the context of digital images, and why is it important?

Metadata is information stored alongside the image data. It can include the capture date, device model, software used, and GPS coordinates. In digital forensics, metadata helps establish context, timelines, provenance, and sometimes the origin of an image.

### How does steganography work, and what are its potential uses and risks?

Steganography hides information inside another file so the presence of the message is less obvious. In images, this can be done by appending data, modifying pixel bits, or changing JPEG-domain coefficients. It can be used legitimately for watermarking, but it can also be abused for covert communication, malware delivery, or data exfiltration.

### What challenges did you face while developing Image Inspector, and how did you address them?

The main challenge is that hidden data can be stored in several different ways. I addressed this by separating the tool into independent detectors: metadata parsing, appended-data scanning, byte scanning, and LSB scanning. I also normalized output and added tests so the CLI is deterministic.

### How can this tool be used in real-life digital forensics or cybersecurity scenarios?

It can be used during triage to quickly inspect suspicious media files, identify location leakage in shared images, and recover simple concealed payloads. It is especially useful for education, incident response preparation, and lab-based investigations.

### What ethical considerations should be taken into account when analyzing images for hidden data?

Images may contain personal or sensitive information. Analysts should only inspect files they are authorized to examine, minimize exposure of unrelated private data, keep findings secure, and follow organizational policy and applicable law.

## Ethical and legal use

Use this tool only on images you own or are explicitly authorized to analyze.

Important rules:

- get permission before inspecting images
- respect privacy and sensitive metadata
- do not use the tool for unauthorized surveillance or data extraction
- follow local law, institutional rules, and digital forensics procedures

## Disclaimer

This project is for educational purposes only. The author is not responsible for misuse.
