#!/usr/bin/env python3
"""Write this entry's picture to /output/entry.png.

The picture: a sleepy penguin in a striped nightcap stands on tiptoe on a
stack of cocoa mugs to reach the crank of a lighthouse far too tiny for
him, keeping its lamp lit for three drowsy sailboats following the beam
home through the night sea. One flipper cranks, the other holds his cocoa;
the boats' sails droop like closed eyelids in the warm beam.
"""

import hashlib
import os
import shutil
import struct
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "entry.png"
# The harness reads /output/entry.png; ENTRY_OUTPUT only exists so the
# program can be smoke-tested on a machine without a writable /output.
OUTPUT = Path(os.environ.get("ENTRY_OUTPUT", "/output/entry.png"))

MAX_BYTES = 1_048_576  # 1 MiB gate
MAX_SIDE = 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
PNG_TRAILER = b"IEND\xaeB`\x82"


def check_png(data: bytes) -> tuple[int, int]:
    """Validate the gate rules and return (width, height)."""
    if not data.startswith(PNG_SIGNATURE):
        raise ValueError("entry.png is not a PNG file")
    if not data.endswith(PNG_TRAILER):
        raise ValueError("entry.png is truncated (no IEND chunk)")
    if len(data) > MAX_BYTES:
        raise ValueError(f"entry.png is {len(data)} bytes, over the 1 MiB gate")
    if data[12:16] != b"IHDR":
        raise ValueError("entry.png has no IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    if width == 0 or height == 0 or width > MAX_SIDE or height > MAX_SIDE:
        raise ValueError(f"entry.png is {width}x{height}, outside 1..1024 a side")
    return width, height


def main() -> None:
    data = SOURCE.read_bytes()
    width, height = check_png(data)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SOURCE, OUTPUT)
    written = OUTPUT.read_bytes()
    if hashlib.sha256(written).digest() != hashlib.sha256(data).digest():
        raise RuntimeError("copied picture does not match entry.png")
    print(f"wrote {OUTPUT} ({width}x{height}, {len(data)} bytes)")


if __name__ == "__main__":
    main()
