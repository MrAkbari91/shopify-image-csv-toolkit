"""Swap the last two numbered image files inside each folder.

This script finds image files with names ending in _<number>.<ext> and swaps the
last two consecutive numbered files in each directory. It can be used to
correct the final two image positions in an ordered sequence.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path
from uuid import uuid4

DEFAULT_ROOT = Path(r"D:\projects\luxica img\all\Rings")
FILENAME_PATTERN = re.compile(r"^(.*_)(\d+)(\.[^.]+)$")
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp"}


def find_numbered_files(folder: Path) -> list[tuple[str, str, int, str]]:
    """Return files that match the numbered suffix pattern."""
    matched_files: list[tuple[str, str, int, str]] = []
    for file in sorted(folder.iterdir()):
        if not file.is_file() or file.suffix.lower() not in IMAGE_EXTENSIONS:
            continue
        match = FILENAME_PATTERN.match(file.name)
        if match:
            prefix, number, ext = match.groups()
            matched_files.append((file.name, prefix, int(number), ext))
    return matched_files


def swap_last_two_files(folder: Path) -> None:
    """Swap the final two consecutive numbered files in the folder."""
    files = find_numbered_files(folder)
    if len(files) < 2:
        return

    files.sort(key=lambda item: item[2])
    second_last, last = files[-2], files[-1]
    file1, prefix1, num1, ext1 = second_last
    file2, prefix2, num2, ext2 = last

    if num2 != num1 + 1:
        return

    path1 = folder / file1
    path2 = folder / file2
    temp_path = folder / f"__temp__{uuid4().hex}{ext1}"
    new_name1 = f"{prefix1}{num2}{ext1}"
    new_name2 = f"{prefix2}{num1}{ext2}"
    new_path1 = folder / new_name1
    new_path2 = folder / new_name2

    print(f"Swapping in folder: {folder}")
    print(f"  {file1} <-> {file2}")

    path1.rename(temp_path)
    path2.rename(new_path2)
    temp_path.rename(new_path1)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Swap the last two numbered image files in each folder."
    )
    parser.add_argument(
        "root",
        nargs="?",
        default=str(DEFAULT_ROOT),
        help="Root folder to scan for numbered image files.",
    )
    args = parser.parse_args()

    root_path = Path(args.root).expanduser().resolve()
    if not root_path.is_dir():
        print(f"[ERROR] Root directory does not exist: {root_path}")
        return 1

    for folder in root_path.rglob("*"):
        if folder.is_dir():
            swap_last_two_files(folder)

    print("Done.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
