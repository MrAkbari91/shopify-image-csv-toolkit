# rename.py

## Purpose

Convert supported image files (`.jpg`, `.jpeg`, `.png`) to `.webp` and rename all processed images inside each folder.

## Behavior

- Traverses the specified root folder recursively.
- Converts non-WEBP images to WEBP.
- Renames all supported images in each directory to `<folder_name>_<index>.webp`.
- Keeps the folder hierarchy intact.

## Usage

```powershell
python rename.py .
```

## Notes

- Requires Pillow or ImageMagick installed.
- If Pillow is available, it uses Pillow first; otherwise it uses ImageMagick.
- The script also processes existing `.webp` files and renames them.
