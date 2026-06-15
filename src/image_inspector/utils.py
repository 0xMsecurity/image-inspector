from __future__ import annotations

import hashlib
import re
from pathlib import Path
from typing import Iterable

OUTPUT_DIR = Path("output")

PGP_ASCII_ARMOR_RE = re.compile(
    rb"-----BEGIN PGP PUBLIC KEY BLOCK-----.*?-----END PGP PUBLIC KEY BLOCK-----",
    re.DOTALL,
)


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def find_pgp_ascii_armor(blob: bytes) -> bytes | None:
    match = PGP_ASCII_ARMOR_RE.search(blob)
    return match.group(0) if match else None


def normalize_text_block(data: bytes | str) -> str:
    if isinstance(data, bytes):
        text = data.decode("utf-8", errors="replace")
    else:
        text = data
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = [line.rstrip() for line in text.split("\n")]
    return "\n".join(lines).strip() + "\n"


def write_text_file(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def chunk_bits_to_bytes(bits: Iterable[int]) -> bytes:
    byte = 0
    count = 0
    out = bytearray()
    for bit in bits:
        byte = (byte << 1) | (bit & 1)
        count += 1
        if count == 8:
            out.append(byte)
            byte = 0
            count = 0
    return bytes(out)