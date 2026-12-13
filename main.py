#!/usr/bin/env python3
"""Write the entry image to /output/entry.png.

The picture is a real photo (PAKUTASO, free for commercial use): a cat
sitting in a pile of shredded toilet paper, the empty roll beside it,
staring at the camera like it has no idea how any of this happened.
It is cropped square and resized to 1024x1024 ahead of time, so this
program only has to copy the bytes where the gate expects them.
"""

import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "cat.jpg")
DEFAULT_OUTPUT = "/output/entry.png"
MAX_BYTES = 1_048_576  # gate cap: 1 MiB
MAX_SIDE = 1024  # gate cap: 1024 by 1024 pixels


def jpeg_size(data: bytes) -> tuple[int, int]:
    """Read (width, height) from the JPEG start-of-frame segment."""
    pos = 2  # skip the SOI marker
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            break
        marker = data[pos + 1]
        length = struct.unpack(">H", data[pos + 2 : pos + 4])[0]
        if marker in (0xC0, 0xC1, 0xC2):  # SOF0, SOF1, SOF2
            height, width = struct.unpack(">HH", data[pos + 5 : pos + 9])
            return width, height
        pos += 2 + length
    raise SystemExit("could not read JPEG dimensions")


def main() -> int:
    output = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_OUTPUT

    with open(SOURCE, "rb") as fh:
        data = fh.read()

    if not data.startswith(b"\xff\xd8\xff"):
        raise SystemExit("cat.jpg is not a JPEG")
    if len(data) > MAX_BYTES:
        raise SystemExit(f"image is {len(data)} bytes, over the 1 MiB gate cap")
    width, height = jpeg_size(data)
    if width > MAX_SIDE or height > MAX_SIDE:
        raise SystemExit(f"image is {width}x{height}, over the 1024px gate cap")

    parent = os.path.dirname(os.path.abspath(output))
    os.makedirs(parent, exist_ok=True)
    with open(output, "wb") as fh:
        fh.write(data)

    print(f"wrote {output} ({len(data)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
