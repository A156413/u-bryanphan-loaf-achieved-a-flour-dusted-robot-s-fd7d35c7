"""Loaf Achieved: A Flour-Dusted Robot's First Sourdough entry.

Copies the bundled picture (entry.jpg, 1024x1024 JPEG) to
/output/entry.png. Gate: whole PNG or JPEG, at most 1 MiB, 1024x1024.
"""

import os
import shutil
import struct

MAX_BYTES = 1_048_576
HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.jpg")


def jpeg_size(data: bytes) -> tuple[int, int]:
    """Read (width, height) from a JPEG's SOF0/SOF2 segment."""
    assert data[:2] == b"\xff\xd8", "not a JPEG"
    i = 2
    while i < len(data) - 9:
        assert data[i] == 0xFF, "corrupt JPEG segment"
        marker = data[i + 1]
        length = struct.unpack(">H", data[i + 2:i + 4])[0]
        if marker in (0xC0, 0xC2):
            height, width = struct.unpack(">HH", data[i + 5:i + 9])
            return width, height
        i += 2 + length
    raise AssertionError("no SOF segment found")


def main() -> None:
    """Validate the bundled JPEG, then copy it verbatim to the output path.

    The copy is byte-for-byte (no re-encode), so the submitted picture keeps
    its original quality; the assertions below guard the size, dimensions,
    and completeness of the file before and after that copy.
    """
    with open(SOURCE, "rb") as fh:
        data = fh.read()
    assert data, "entry.jpg is empty"
    # Fail loudly rather than submit an over-limit or wrong-size picture.
    assert len(data) <= MAX_BYTES, f"image is {len(data)} bytes, limit {MAX_BYTES}"
    assert jpeg_size(data) == (1024, 1024), f"image is {jpeg_size(data)}, want (1024, 1024)"
    # A truncated upload would still pass the header checks above.
    assert data[-2:] == b"\xff\xd9", "JPEG missing end-of-image marker (truncated?)"
    os.makedirs("/output", exist_ok=True)
    path = "/output/entry.png"
    shutil.copyfile(SOURCE, path)
    os.chmod(path, 0o644)
    # Confirm the copy landed intact before reporting success.
    assert os.path.getsize(path) == len(data), "copied file size mismatch"
    print(f"wrote {path}: {len(data)} bytes, 1024x1024")


if __name__ == "__main__":
    main()
