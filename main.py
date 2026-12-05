#!/usr/bin/env python3
"""Copy the finished news image to the output directory and verify it."""

import hashlib
import os
import shutil
import sys
from pathlib import Path

EXPECTED_SIZE = (1024, 1024)
MAX_BYTES = 1024 * 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def fail(message):
    print(f"entry check failed: {message}", file=sys.stderr)
    return 1


def png_dimensions(data):
    if len(data) < 24 or not data.startswith(PNG_MAGIC):
        return None
    width = int.from_bytes(data[16:20], "big")
    height = int.from_bytes(data[20:24], "big")
    return width, height


def main():
    here = Path(__file__).resolve().parent
    source = here / "entry.png"
    if not source.is_file():
        return fail(f"missing {source}")
    data = source.read_bytes()
    if not data:
        return fail("entry.png is empty")
    if len(data) > MAX_BYTES:
        return fail(f"entry.png is {len(data)} bytes, over {MAX_BYTES}")
    dims = png_dimensions(data)
    if dims != EXPECTED_SIZE:
        return fail(f"entry.png dimensions {dims}, expected {EXPECTED_SIZE}")
    digest = hashlib.sha256(data).hexdigest()
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.png"
    shutil.copyfile(source, target)
    try:
        os.chmod(target, 0o644)
    except OSError:
        pass
    written = target.read_bytes()
    if hashlib.sha256(written).hexdigest() != digest:
        return fail("output copy does not match entry.png")
    print(f"wrote {target} ({len(written)} bytes, sha256 {digest[:16]}...)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
