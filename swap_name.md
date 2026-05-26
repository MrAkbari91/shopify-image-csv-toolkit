# swap_name.ps1

## Purpose

Rotate numeric image file names within each folder so that the lowest number wraps to the highest number.

## Behavior

- Examines folders recursively under the configured root.
- Locates files with pure numeric base names, e.g. `1.jpg`, `2.jpg`, etc.
- Renames each file temporarily to avoid collisions.
- Decrements each number by one, and renames `1` to the maximum value.

## Usage

```powershell
powershell -File swap_name.ps1
```

## Notes

- This is a PowerShell script and should be run in PowerShell.
- Adjust the `$root` variable at the top of the script before running.
