#!/usr/bin/env python3
"""GrandpaBirthdayNap entry program.

Copies the bundled birthday picture to the output directory and verifies
it with the standard library only: PNG signature, IHDR dimensions, and
the competition size limits (at most 1024 by 1024 pixels and 1 MiB).
"""

import os
import shutil
import struct
import sys
from pathlib import Path

MAX_BYTES = 1_048_576
MAX_DIMENSION = 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def verify_png(path: Path) -> tuple[int, int]:
    """Return (width, height) after checking the PNG header and size."""
    data = path.read_bytes()
    if len(data) > MAX_BYTES:
        raise ValueError(f"entry.png is {len(data)} bytes, over the 1 MiB limit")
    if not data.startswith(PNG_SIGNATURE):
        raise ValueError("entry.png does not start with a PNG signature")
    # The IHDR chunk follows the signature: length (4), type (4), then
    # width and height as big-endian unsigned 32-bit integers.
    if data[12:16] != b"IHDR":
        raise ValueError("entry.png is missing its IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    if width > MAX_DIMENSION or height > MAX_DIMENSION:
        raise ValueError(f"entry.png is {width}x{height}, over 1024x1024")
    return width, height


def main() -> int:
    source = Path(__file__).resolve().parent / "entry.png"
    output_dir = Path(os.environ.get("OUTPUT_DIR", "/output"))
    output_dir.mkdir(parents=True, exist_ok=True)

    # Clean only the contents of the output directory, never the
    # directory itself, which may be a mount point in the grader.
    for child in output_dir.iterdir():
        if child.is_dir() and not child.is_symlink():
            shutil.rmtree(child)
        else:
            child.unlink()

    destination = output_dir / "entry.png"
    shutil.copyfile(source, destination)
    width, height = verify_png(destination)
    print(f"entry.png written: {width}x{height}, {destination.stat().st_size} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
