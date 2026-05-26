# merge_images.ps1

## Purpose

Copy all supported image files from a recursive source folder tree into a single destination folder.

## Behavior

- Uses PowerShell to find image files under the configured source path.
- Creates the destination folder if it does not exist.
- Copies each image file to the destination directory.

## Usage

```powershell
powershell -File merge_images.ps1
```

## Notes

- Update `$source` and `$destination` variables at the top before running.
- Supported extensions include `.jpg`, `.jpeg`, `.png`, `.webp`, `.gif`, and `.bmp`.
