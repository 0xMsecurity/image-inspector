from __future__ import annotations

import argparse
from pathlib import Path

from image_inspector.cli import run
from image_inspector.metadata_extractor import extract_metadata
from image_inspector.stego_extractor import extract_steganography

ROOT = Path(__file__).resolve().parents[1]
RESOURCES = ROOT / "resources"


def test_metadata_extracts_xmp_gps() -> None:
    report = extract_metadata(RESOURCES / "image-example1.jpeg")
    assert report.gps_latitude is not None
    assert report.gps_longitude is not None
    assert round(report.gps_latitude, 3) == 32.087
    assert round(report.gps_longitude, 3) == 34.885


def test_stego_example1_appended_payload() -> None:
    report = extract_steganography(RESOURCES / "image-example1.jpeg")
    assert report.found is True
    assert report.hidden_data is not None
    assert report.hidden_data.startswith("-----BEGIN PGP PUBLIC KEY BLOCK-----")
    assert report.hidden_data.strip().endswith("-----END PGP PUBLIC KEY BLOCK-----")


def test_stego_example3_finds_payload_for_fixture() -> None:
    report = extract_steganography(RESOURCES / "image-example3.jpeg")
    assert report.found is True
    assert report.hidden_data is not None
    assert report.hidden_data.startswith("-----BEGIN PGP PUBLIC KEY BLOCK-----")
    assert "=SXXm" in report.hidden_data


def test_cli_writes_output_file(tmp_path: Path) -> None:
    output = tmp_path / "report.txt"
    args = argparse.Namespace(
        metadata=True,
        steganography=False,
        output=str(output),
        image=str(RESOURCES / "image-example1.jpeg"),
    )
    result = run(args)
    assert result.success is True
    assert output.exists()
    text = output.read_text(encoding="utf-8")
    assert "Lat/Lon:" in text
