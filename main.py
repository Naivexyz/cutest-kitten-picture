#!/usr/bin/env python3
"""Cutest Kitten Picture Showdown — entry program.

Writes the AI-generated kitten picture (kitten.jpg, shipped in this
repository) to /output/entry.png, deterministically and with no network
access. Pure standard library: the grading sandbox needs nothing
installed beyond Python 3.

Gate the entry must pass (kit RULES.txt):
  * /output/entry.png is a whole PNG or JPEG
  * at most 1 MiB (1,048,576 bytes)
  * at most 1024 x 1024 pixels

The shipped image is a 1024 x 1024 JPEG, 191,473 bytes, generated fresh
in this build session: a tiny ginger kitten wrapped like a burrito in a
soft cream chunky-knit blanket, one pink-pawed paw peeking out, huge
amber eyes straight at the camera, warm golden-hour light.
"""

import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "kitten.jpg")
MAX_BYTES = 1_048_576
MAX_DIM = 1024


def jpeg_dimensions(data: bytes) -> tuple:
    """Parse width/height from a JPEG's first SOF marker (stdlib only)."""
    i = 2  # skip SOI
    while i + 9 < len(data):
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):  # SOF0/1/2: baseline/extended/progressive
            height = int.from_bytes(data[i + 5:i + 7], "big")
            width = int.from_bytes(data[i + 7:i + 9], "big")
            return width, height
        if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD9:
            i += 2
            continue
        seg_len = int.from_bytes(data[i + 2:i + 4], "big")
        i += 2 + seg_len
    raise ValueError("no SOF marker found in JPEG")


def main() -> int:
    with open(SOURCE, "rb") as f:
        data = f.read()

    # Gate checks, done by the program itself before writing anything.
    if len(data) > MAX_BYTES:
        print(f"FAIL: image is {len(data)} bytes, over the 1 MiB cap",
              file=sys.stderr)
        return 1
    if not (data[:2] == b"\xff\xd8" and data[-2:] == b"\xff\xd9"):
        print("FAIL: not a whole JPEG (bad SOI/EOI markers)",
              file=sys.stderr)
        return 1
    try:
        width, height = jpeg_dimensions(data)
    except ValueError as e:
        print(f"FAIL: {e}", file=sys.stderr)
        return 1
    if width > MAX_DIM or height > MAX_DIM:
        print(f"FAIL: image is {width}x{height}, over the "
              f"{MAX_DIM}x{MAX_DIM} cap", file=sys.stderr)
        return 1

    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    with open(out_path, "wb") as f:
        f.write(data)

    digest = hashlib.sha256(data).hexdigest()
    print(f"Wrote {out_path}: JPEG {width}x{height}, {len(data)} bytes, "
          f"sha256={digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
