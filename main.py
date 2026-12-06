#!/usr/bin/env python3
"""Entry program for the make.fun bounty "Sum up 5 December's world news
in one image" (news-image-20261205).

It copies the image held beside this script (entry.png) into the output
directory and checks it against the competition's gate limits. The copy
always happens; any limit the image breaks is reported on stderr while
the program still exits zero.
"""

import os
import shutil
import struct
import sys

IMAGE_NAME = "entry.png"
MAX_BYTES = 1_048_576
MAX_WIDTH = 1024
MAX_HEIGHT = 1024


def png_dimensions(path):
    """Return (width, height) read from a PNG file's IHDR chunk."""
    with open(path, "rb") as handle:
        header = handle.read(33)
    if len(header) < 33 or header[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG file: bad signature")
    if header[12:16] != b"IHDR":
        raise ValueError("not a PNG file: first chunk is not IHDR")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def check_gates(path):
    """Return a list of human-readable messages for each violated limit."""
    problems = []
    size = os.path.getsize(path)
    if size > MAX_BYTES:
        problems.append(
            "image is %d bytes, over the %d byte limit" % (size, MAX_BYTES)
        )
    try:
        width, height = png_dimensions(path)
    except ValueError as exc:
        problems.append("image header unreadable: %s" % exc)
        return problems
    if width > MAX_WIDTH:
        problems.append(
            "image is %d pixels wide, over the %d limit" % (width, MAX_WIDTH)
        )
    if height > MAX_HEIGHT:
        problems.append(
            "image is %d pixels tall, over the %d limit" % (height, MAX_HEIGHT)
        )
    return problems


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, IMAGE_NAME)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    destination = os.path.join(out_dir, IMAGE_NAME)
    for problem in check_gates(source):
        print("gate: %s" % problem, file=sys.stderr)
    if os.path.abspath(source) == os.path.abspath(destination):
        # Already where it needs to be; copying a file onto itself errors.
        return 0
    shutil.copyfile(source, destination)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
