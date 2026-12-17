#!/usr/bin/env python3
"""Plugging In the Moon.

A retro-futuristic mission patch for the autonomous night-shift operator:
a teal robot in a headset reaches up and plugs its orange switchboard cable
straight into a huge cream crescent moon, inside a stitched circular patch
with a NIGHT SHIFT OPERATOR ribbon. Flat navy, cream, orange and teal
screen-print shapes, readable at sleeve-patch size.

The artwork ships beside this program as patch.jpg (1024x1024 JPEG). The
program checks it against the competition gate -- a whole JPEG, exactly
1024 by 1024 pixels, no more than 1 MiB -- then writes those exact bytes,
deterministically, to /output/entry.png. Set $ENTRY_OUT to send the copy
somewhere else for a local preview. Pure Python standard library, offline.
"""

import os
import struct
import sys

GATE_MAX_BYTES = 1024 * 1024
GATE_WIDTH = 1024
GATE_HEIGHT = 1024
ASSET_NAME = "patch.jpg"


def read_jpeg_dimensions(blob):
    """Pull (width, height) out of a JPEG start-of-frame segment."""
    if len(blob) < 4 or blob[0] != 0xFF or blob[1] != 0xD8:
        raise ValueError("asset does not start with a JPEG SOI marker")
    cursor = 2
    while cursor + 4 <= len(blob):
        if blob[cursor] != 0xFF:
            raise ValueError("corrupt JPEG segment at offset %d" % cursor)
        marker = blob[cursor + 1]
        # Standalone markers carry no length field.
        if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
            cursor += 2
            continue
        seg_len = struct.unpack(">H", blob[cursor + 2:cursor + 4])[0]
        if seg_len < 2 or cursor + 2 + seg_len > len(blob):
            raise ValueError("truncated JPEG segment at offset %d" % cursor)
        # SOF0..SOF15 hold the frame size, except DHT, JPG and DAC.
        if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
            height, width = struct.unpack(
                ">HH", blob[cursor + 5:cursor + 9])
            return width, height
        if marker == 0xDA:  # start of scan: header search is over
            break
        cursor += 2 + seg_len
    raise ValueError("no JPEG frame header found")


def load_patch():
    """Read the patch artwork that sits next to this program."""
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, ASSET_NAME), "rb") as handle:
        return handle.read()


def enforce_gate(blob):
    """Raise unless the artwork fits the gate exactly; return its size."""
    if len(blob) > GATE_MAX_BYTES:
        raise ValueError(
            "patch is %d bytes, over the 1 MiB gate" % len(blob))
    if not blob.endswith(b"\xff\xd9"):
        raise ValueError("patch is not a whole JPEG (no EOI marker)")
    width, height = read_jpeg_dimensions(blob)
    if (width, height) != (GATE_WIDTH, GATE_HEIGHT):
        raise ValueError(
            "patch is %dx%d, gate wants %dx%d"
            % (width, height, GATE_WIDTH, GATE_HEIGHT))
    return width, height


def write_entry(blob):
    """Write the verified bytes to the entry path, creating folders."""
    target = os.environ.get("ENTRY_OUT", "/output/entry.png")
    folder = os.path.dirname(target)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(target, "wb") as handle:
        handle.write(blob)
    return target


def main():
    blob = load_patch()
    width, height = enforce_gate(blob)
    target = write_entry(blob)
    print("wrote %s %dx%d %d bytes" % (target, width, height, len(blob)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
