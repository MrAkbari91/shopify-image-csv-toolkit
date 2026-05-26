# Image File Utilities

A small utility collection for managing image files and Shopify CSV image data.

## Recommended project name

`shopify-image-csv-toolkit`

## Purpose

This project contains tools to:

- Convert and rename images to `.webp` inside folder-based image collections (`rename.py`).
- Scan local SKU product folders and update a Shopify CSV export with new image rows (`update_csv.py`).
- Swap the last two numbered image files in a folder sequence (`swap.py`).
- Rotate numeric image filename assignments downward by one (`swap_name.ps1`).
- Copy all images from a source tree into a single destination folder (`merge_images.ps1`).

## Files

- `rename.py` - Convert JPG/JPEG/PNG images to webp and rename them sequentially per folder.
- `update_csv.py` - Build a new Shopify CSV export with appended image rows from local product folders.
- `swap.py` - Swap the final two numbered image files in each folder.
- `swap_name.ps1` - Rotate numeric image file names in a folder sequence using PowerShell.
- `merge_images.ps1` - Merge all supported image files from a source tree into one destination directory.

## Usage

### `rename.py`

```powershell
python rename.py path\to\root\folder
```

### `update_csv.py`

```powershell
python update_csv.py --csv products_export_1.csv --output products_export_updated.csv --root . --cdn-base https://cdn.shopify.com/.../files/
```

### `swap.py`

```powershell
python swap.py path\to\root\folder
```

### PowerShell scripts

```powershell
powershell -File merge_images.ps1
powershell -File swap_name.ps1
```

## Notes

- `swap_name.ps1` is a PowerShell script and must be run with PowerShell.
- `merge_images.ps1` will create the destination folder if it does not exist.
- `update_csv.py` now uses CLI arguments and writes a log file by default.
