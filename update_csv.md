# update_csv.py

## Purpose

Read a Shopify CSV export, scan local SKU folders, and update image data by shifting existing image positions and appending new image rows.

## Behavior

- Scans the root directory for category folders.
- Maps normalized SKU folder names to product folders.
- Reads the input CSV file.
- Updates existing image positions to make room for new images.
- Appends new image rows using the configured CDN base URL.
- Writes a new CSV output file with the updated rows.

## Usage

```powershell
python update_csv.py --csv products_export_1.csv --output products_export_updated.csv --root . --cdn-base https://cdn.shopify.com/.../files/
```

## Notes

- The default CSV file name is `products_export_1.csv`.
- The default output file name is `products_export_updated.csv`.
- The script creates and writes a log file for every run.
