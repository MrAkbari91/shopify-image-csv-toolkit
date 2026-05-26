"""Process a Shopify CSV file and update image rows based on local SKU folders.

This script scans the current working directory for SKU-named product folders,
reads a Shopify CSV export, adjusts existing image positions, and appends new
image rows using a configured CDN base URL.
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
from datetime import datetime
from pathlib import Path

DEFAULT_CSV_FILE = "products_export_1.csv"
DEFAULT_OUTPUT_FILE = "products_export_updated.csv"
DEFAULT_CDN_BASE = (
    "https://cdn.shopify.com/s/files/1/0977/7505/9310/files/"
)
IMAGE_EXTENSIONS = (".webp", ".jpg", ".jpeg", ".png")


def normalize_sku(value: str | None) -> str:
    """Normalize SKU values so LXNK-13 and LXNK13 match."""
    if value is None:
        return ""
    return re.sub(r"[^A-Za-z0-9]+", "", value).upper().strip()


def log(message: str, log_file: Path) -> None:
    """Write a log line to stdout and the log file."""
    print(message)
    with log_file.open("a", encoding="utf-8") as handler:
        handler.write(message + "\n")


def create_log_file(log_file: Path) -> None:
    """Create or truncate the log file with an initial header."""
    with log_file.open("w", encoding="utf-8") as handler:
        handler.write("========================================\n")
        handler.write("SHOPIFY CSV IMAGE PROCESS LOG\n")
        handler.write(f"Time: {datetime.now()}\n")
        handler.write("========================================\n\n")


def scan_sku_folders(root_dir: Path, log_file: Path) -> dict[str, Path]:
    """Scan category folders and map normalized SKUs to their product folder paths."""
    sku_folder_map: dict[str, Path] = {}

    log("\n[STEP] Scanning category folders...\n", log_file)

    for category_path in sorted(root_dir.iterdir()):
        if not category_path.is_dir():
            continue

        if category_path.name.startswith(".") or category_path.name == "__pycache__":
            continue

        log(f"[CATEGORY] {category_path.name}", log_file)

        for product_path in sorted(category_path.iterdir()):
            if not product_path.is_dir():
                continue

            normalized_folder_sku = normalize_sku(product_path.name)
            if not normalized_folder_sku:
                continue

            if normalized_folder_sku in sku_folder_map:
                log(
                    f"   [WARNING] Duplicate normalized SKU: "
                    f"{product_path.name} conflicts with "
                    f"{sku_folder_map[normalized_folder_sku].name}",
                    log_file,
                )
                continue

            sku_folder_map[normalized_folder_sku] = product_path
            log(
                f"   [FOUND SKU] {product_path.name} -> {normalized_folder_sku}",
                log_file,
            )

    log(f"\n[INFO] Total SKU folders found: {len(sku_folder_map)}", log_file)
    return sku_folder_map


def load_csv(csv_file: Path, log_file: Path) -> tuple[list[dict[str, str]], list[str]]:
    """Load rows and headers from the input CSV file."""
    try:
        with csv_file.open("r", encoding="utf-8-sig", newline="") as handler:
            reader = csv.DictReader(handler)
            rows = list(reader)
            headers = reader.fieldnames or []

        log(f"[SUCCESS] CSV Loaded: {csv_file}", log_file)
        log(f"[INFO] Total Rows: {len(rows)}", log_file)
        if not headers:
            raise ValueError("CSV file contains no headers.")
        return rows, headers
    except Exception as exc:
        log("[ERROR] Failed reading CSV", log_file)
        log(str(exc), log_file)
        raise


def collect_image_data(
    rows: list[dict[str, str]],
    sku_folder_map: dict[str, Path],
    log_file: Path,
) -> tuple[dict[str, int], dict[str, list[tuple[int, str]]]]:
    """Collect image filenames and positions for each handle from local folders."""
    handle_new_image_count: dict[str, int] = {}
    handle_image_data: dict[str, list[tuple[int, str]]] = {}

    log("\n[STEP] Collecting image data...\n", log_file)

    for row in rows:
        sku = (row.get("Variant SKU") or "").strip()
        handle = (row.get("Handle") or "").strip()
        normalized_sku = normalize_sku(sku)

        if not normalized_sku or not handle:
            continue

        if normalized_sku not in sku_folder_map:
            log(
                f"[WARNING] Folder not found for SKU: {sku} (normalized: {normalized_sku})",
                log_file,
            )
            continue

        folder_path = sku_folder_map[normalized_sku]
        images = sorted(
            file.name for file in folder_path.iterdir()
            if file.is_file() and file.suffix.lower() in IMAGE_EXTENSIONS
        )

        if not images:
            log(f"[WARNING] No images found for SKU: {sku}", log_file)
            continue

        image_data: list[tuple[int, str]] = []
        for image in images:
            match = re.search(r"_(\d+)\.", image)
            position = int(match.group(1)) if match else 999
            image_data.append((position, image))

        image_data.sort(key=lambda item: item[0])
        handle_new_image_count[handle] = len(image_data)
        handle_image_data[handle] = image_data

        log(f"[IMAGE DATA] {handle} -> {len(image_data)} images", log_file)

    return handle_new_image_count, handle_image_data


def update_positions(
    rows: list[dict[str, str]],
    handle_new_image_count: dict[str, int],
    log_file: Path,
) -> list[dict[str, str]]:
    """Shift existing Shopify image positions to make room for new images."""
    log("\n[STEP] Updating old image positions...\n", log_file)
    updated_rows: list[dict[str, str]] = []

    for index, row in enumerate(rows, start=1):
        try:
            handle = (row.get("Handle") or "").strip()
            existing_image_src = (row.get("Image Src", "") or "").strip()
            existing_position = (row.get("Image Position", "") or "").strip()

            if (
                handle in handle_new_image_count
                and existing_image_src
                and existing_position.isdigit()
            ):
                old_position = int(existing_position)
                new_position = old_position + handle_new_image_count[handle]
                row["Image Position"] = str(new_position)
                log(
                    f"[POSITION SHIFTED] {handle}: {old_position} -> {new_position}",
                    log_file,
                )

            updated_rows.append(row)
        except Exception as exc:
            log(f"[ERROR] Failed processing row: {index}", log_file)
            log(str(exc), log_file)

    return updated_rows


def add_new_image_rows(
    updated_rows: list[dict[str, str]],
    headers: list[str],
    handle_image_data: dict[str, list[tuple[int, str]]],
    cdn_base: str,
    log_file: Path,
) -> list[dict[str, str]]:
    """Append new image rows for each product handle."""
    log("\n[STEP] Adding new image rows...\n", log_file)

    final_rows: list[dict[str, str]] = []
    processed_handles: set[str] = set()

    for row in updated_rows:
        final_rows.append(row)
        handle = (row.get("Handle") or "").strip()
        if not handle or handle in processed_handles or handle not in handle_image_data:
            continue

        processed_handles.add(handle)
        image_data = handle_image_data[handle]

        log("\n----------------------------------------", log_file)
        log(f"[ADDING IMAGES] {handle}", log_file)

        for position, image in image_data:
            image_row = {key: "" for key in headers}
            image_url = cdn_base + image
            image_row["Handle"] = handle
            image_row["Image Src"] = image_url
            image_row["Image Position"] = str(position)
            final_rows.append(image_row)
            log(f"[NEW IMAGE] Position={position} File={image}", log_file)
            log(f"   URL: {image_url}", log_file)

    return final_rows


def write_csv(output_file: Path, headers: list[str], rows: list[dict[str, str]], log_file: Path) -> None:
    """Write the updated rows to the output CSV file."""
    try:
        with output_file.open("w", encoding="utf-8-sig", newline="") as handler:
            writer = csv.DictWriter(handler, fieldnames=headers)
            writer.writeheader()
            writer.writerows(rows)

        log(f"[SUCCESS] CSV Generated: {output_file}", log_file)
    except Exception as exc:
        log("[ERROR] Failed writing CSV", log_file)
        log(str(exc), log_file)
        raise


def summarize(log_file: Path, rows: list[dict[str, str]], final_rows: list[dict[str, str]], processed_handles: set[str]) -> None:
    """Write a final summary to the log."""
    log("\n========================================", log_file)
    log("PROCESS COMPLETED", log_file)
    log("========================================", log_file)
    log(f"Total Original Rows : {len(rows)}", log_file)
    log(f"Total Final Rows    : {len(final_rows)}", log_file)
    log(f"Total Handles       : {len(processed_handles)}", log_file)
    log("\nGenerated Files:", log_file)
    log(f"1. {log_file}", log_file)
    log(f"2. {output_file}", log_file)
    log("\n========================================", log_file)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Update a Shopify CSV with local product image data from SKU folders."
    )
    parser.add_argument("--csv", default=DEFAULT_CSV_FILE, help="Input CSV file path.")
    parser.add_argument("--output", default=DEFAULT_OUTPUT_FILE, help="Output CSV file path.")
    parser.add_argument("--root", default=".", help="Root directory containing category/product folders.")
    parser.add_argument("--cdn-base", default=DEFAULT_CDN_BASE, help="Base CDN URL for image files.")
    parser.add_argument("--log", default=f"process_log_{datetime.now().strftime('%Y_%m_%d_%I_%M_%S_%p')}.log", help="Log file path.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    log_file = Path(args.log)
    create_log_file(log_file)
    log("========================================", log_file)
    log("STARTING PROCESS", log_file)
    log("========================================", log_file)

    root_dir = Path(args.root).resolve()
    if not root_dir.is_dir():
        log(f"[ERROR] Root directory does not exist: {root_dir}", log_file)
        return 1

    csv_file = Path(args.csv)
    if not csv_file.is_file():
        log(f"[ERROR] Input CSV file does not exist: {csv_file}", log_file)
        return 1

    try:
        sku_folder_map = scan_sku_folders(root_dir, log_file)
        rows, headers = load_csv(csv_file, log_file)
        handle_new_image_count, handle_image_data = collect_image_data(rows, sku_folder_map, log_file)
        updated_rows = update_positions(rows, handle_new_image_count, log_file)
        final_rows = add_new_image_rows(updated_rows, headers, handle_image_data, args.cdn_base, log_file)
        write_csv(Path(args.output), headers, final_rows, log_file)
        summarize(log_file, rows, final_rows, set(handle_image_data.keys()))
        return 0
    except Exception:
        log("[ERROR] Process terminated due to an exception.", log_file)
        return 1


if __name__ == "__main__":
    sys.exit(main())

