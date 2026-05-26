#!/usr/bin/env python3
"""Convert images to WEBP and rename them sequentially inside each folder.

This script processes a root directory recursively, converts supported images
(JPG/JPEG/PNG) to WEBP, and renames all images inside each folder to a
consistent pattern: <folder_name>_<index>.webp.
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path
from uuid import uuid4

try:
    from PIL import Image
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

SUPPORTED_SOURCE_SUFFIXES = {".jpg", ".jpeg", ".png"}
TARGET_SUFFIX = ".webp"


def find_magick() -> str | None:
    """Find ImageMagick executable in PATH."""
    return shutil.which("magick") or shutil.which("magick.exe")


MAGICK_CMD = find_magick()


def convert_with_pillow(src: Path, dst: Path) -> None:
    """Convert an image to WEBP using Pillow."""
    with Image.open(src) as image:
        image.save(dst, format="WEBP", quality=95, method=6)


def convert_with_magick(src: Path, dst: Path) -> None:
    """Convert an image to WEBP using ImageMagick."""
    subprocess.run([MAGICK_CMD, str(src), str(dst)], check=True)


def convert_image(src: Path, dst: Path) -> None:
    """Convert an image using the first available converter."""
    if PIL_AVAILABLE:
        convert_with_pillow(src, dst)
    elif MAGICK_CMD:
        convert_with_magick(src, dst)
    else:
        raise RuntimeError(
            "No image converter available: install Pillow or add ImageMagick to PATH."
        )


def gather_images(folder: Path) -> list[Path]:
    """Return supported image files to process in the given folder."""
    return [
        item
        for item in sorted(folder.iterdir(), key=lambda p: (p.suffix.lower(), p.name.lower()))
        if item.is_file() and item.suffix.lower() in SUPPORTED_SOURCE_SUFFIXES | {TARGET_SUFFIX}
    ]


def process_folder(folder: Path) -> int:
    """Convert and rename all supported images inside a single folder."""
    items = gather_images(folder)
    if not items:
        return 0

    temp_paths: list[Path] = []

    for item in items:
        temp_path = folder / f".tmp-{uuid4().hex}{TARGET_SUFFIX}"
        if item.suffix.lower() == TARGET_SUFFIX:
            item.rename(temp_path)
        else:
            convert_image(item, temp_path)
            item.unlink()
        temp_paths.append(temp_path)

    for index, temp_path in enumerate(temp_paths, start=1):
        final_path = folder / f"{folder.name}_{index}{TARGET_SUFFIX}"
        if final_path.exists() and final_path != temp_path:
            final_path.unlink()
        temp_path.rename(final_path)

    return len(temp_paths)


def iter_target_folders(root: Path):
    """Yield the root folder and every nested directory to process."""
    if root.is_dir():
        yield root
    for item in sorted(root.rglob("*")):
        if item.is_dir():
            yield item


def main(root: Path) -> int:
    """Main entry point for processing the root folder."""
    if not root.exists():
        print(f"[ERROR] Path does not exist: {root}")
        return 1

    root = root.resolve()
    total_processed = 0

    for folder in iter_target_folders(root):
        processed = process_folder(folder)
        if processed:
            print(f"[INFO] Processed {folder} ({processed} image(s))")
            total_processed += processed

    print(f"[INFO] Completed. Total processed images: {total_processed}")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Convert JPG/JPEG/PNG images to WEBP and rename images sequentially by folder name."
    )
    parser.add_argument(
        "root",
        nargs="?",
        default=".",
        help="Root folder to process (default: current directory).",
    )
    args = parser.parse_args()

    if not PIL_AVAILABLE and not MAGICK_CMD:
        print("[ERROR] Pillow is not installed and ImageMagick was not found in PATH.")
        print("Install Pillow with: pip install pillow")
        print("Or install ImageMagick and ensure 'magick' is on PATH.")
        sys.exit(1)

    sys.exit(main(Path(args.root)))
