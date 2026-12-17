"""Write the bundled artwork out to /output/entry.png.

The picture is pre-rendered and shipped beside this program as
entry.png, so running it needs no image library at all: the Python
standard library alone validates the bundled bytes and copies them
to the output path, byte for byte, on every run. That keeps the
entry deterministic and immune to whatever imaging packages happen
to be (or not be) installed in the environment that runs it.
"""

import os
import struct
import sys
from pathlib import Path

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
IEND_TRAILER = b"\x00\x00\x00\x00IEND\xaeB`\x82"
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_BYTES = 1024 * 1024
DEFAULT_OUTPUT = "/output/entry.png"


def fail(message):
    print(f"error: {message}", file=sys.stderr)
    return 1


def bundled_picture():
    return Path(__file__).resolve().parent / "entry.png"


def check_picture(data):
    """Return an error string if data is not the expected PNG, else None."""
    if not data:
        return "bundled entry.png is empty"
    if len(data) > MAX_BYTES:
        return f"bundled entry.png is {len(data)} bytes, over the {MAX_BYTES}-byte limit"
    if not data.startswith(PNG_SIGNATURE):
        return "bundled entry.png does not start with the PNG signature"
    if len(data) < 33 or data[12:16] != b"IHDR":
        return "bundled entry.png is missing its IHDR chunk"
    ihdr_length = struct.unpack(">I", data[8:12])[0]
    if ihdr_length != 13:
        return f"bundled entry.png has a malformed IHDR chunk (length {ihdr_length})"
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        return (
            f"bundled entry.png is {width}x{height}, "
            f"expected {EXPECTED_WIDTH}x{EXPECTED_HEIGHT}"
        )
    if not data.endswith(IEND_TRAILER):
        return "bundled entry.png does not end with the IEND trailer (truncated?)"
    return None


def main():
    source = bundled_picture()
    try:
        data = source.read_bytes()
    except OSError as exc:
        return fail(f"cannot read bundled picture {source}: {exc}")

    problem = check_picture(data)
    if problem is not None:
        return fail(problem)

    override = os.environ.get("OUTPUT_PATH", "").strip()
    output = Path(override) if override else Path(DEFAULT_OUTPUT)
    try:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_bytes(data)
        if output.read_bytes() != data:
            return fail(f"written {output} does not match the bundled picture")
    except OSError as exc:
        return fail(f"cannot write {output}: {exc}")

    print(f"wrote {output}: {EXPECTED_WIDTH}x{EXPECTED_HEIGHT} PNG, {len(data)} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
