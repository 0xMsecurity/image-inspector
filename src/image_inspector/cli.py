from __future__ import annotations

import argparse
from pathlib import Path

from .metadata_extractor import extract_metadata
from .models import CliResult
from .stego_extractor import extract_steganography
from .utils import write_text_file, OUTPUT_DIR 


DESCRIPTION = "Welcome to Image Inspector"

# parse arguments > cli
def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="image-inspector",
        description=DESCRIPTION,
        formatter_class=argparse.RawTextHelpFormatter,
    )
    parser.add_argument(
        "image",
        nargs="?",
        help="Path to the image file to analyze",
    )
    parser.add_argument(
        "-m",
        "--metadata",
        action="store_true",
        help="Extract metadata from the image (e.g., geolocation, device info)",
    )
    parser.add_argument(
        "-s",
        "--steganography",
        action="store_true",
        help="Detect and extract hidden data from the image using steganography techniques",
    )
    parser.add_argument(
        "-o",
        "--output",
        help="Specify the file name to save output",
    )
    return parser


def run(args: argparse.Namespace) -> CliResult:
    if not args.metadata and not args.steganography:
        raise ValueError("Select at least one analysis option: -m and/or -s")
    if not args.image:
        raise ValueError("An input image path is required")

    image_path = Path(args.image)
    if not image_path.is_file():
        raise FileNotFoundError(f"Input image not found: {image_path}")

    sections: list[str] = []

    if args.metadata:
        metadata = extract_metadata(image_path)
        sections.append(metadata.to_text())

    if args.steganography:
        stego = extract_steganography(image_path)
        sections.append(stego.to_text().rstrip())

    report = "\n\n".join(section.strip() for section in sections).strip() + "\n"

    # output
    output_path = None
    if args.output:
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        output_path = OUTPUT_DIR / args.output
        write_text_file(output_path, report)

    return CliResult(success=True, report_text=report, output_path=output_path)


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        result = run(args)
    except Exception as exc:
        parser.exit(1, f"Error: {exc}\n")

    print(result.report_text, end="")
    if result.output_path is not None:
        print(f"Data saved in {result.output_path}")
    return 0