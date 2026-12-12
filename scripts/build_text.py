"""Canonical byte representation for versioned assets and generated text."""

from hashlib import sha256
from pathlib import Path


def asset_version(path: Path) -> str:
    """Hash the LF representation of a CSS or JavaScript asset."""
    return sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()[:12]


def write_generated_text(path: Path, text: str) -> None:
    path.write_text(text, encoding="utf-8", newline="\n")
