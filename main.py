#!/usr/bin/env python3
"""Entry point for the make.fun submission.

Copies the pre-rendered entry image (image.png, produced by
generate_image.py) into /output/entry.png, as the bounty requires.
No network, no randomness: the output bytes are the image bytes.
"""

import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "image.png"
DEST = Path("/output/entry.png")


def main() -> None:
    DEST.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SOURCE, DEST)
    print(f"entry image written to {DEST} ({DEST.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
