# swap.py

## Purpose

Swap the last two consecutively numbered image files in each folder.

## Behavior

- Searches folders recursively under the given root.
- Finds files matching the pattern `<prefix>_<number>.<ext>`.
- If the final two numbers are consecutive, swaps their filenames safely using a temporary file.

## Usage

```powershell
python swap.py D:\projects\luxica img\all\Rings
```

## Notes

- The script only swaps files when the last two numbered names are consecutive.
- It uses a temporary file name to avoid filename collisions during the swap.
