# Merge all supported image files from a source folder tree into a single destination folder.
#
# Adjust the source and destination paths below before running this script.

$source = "D:\projects\luxica img\all"
$destination = "D:\projects\luxica img\all_images"

if (-not (Test-Path -Path $source -PathType Container)) {
    Write-Host "[ERROR] Source folder does not exist: $source"
    exit 1
}

if (-not (Test-Path -Path $destination -PathType Container)) {
    New-Item -ItemType Directory -Force -Path $destination | Out-Null
}

Get-ChildItem -Path $source -Recurse -File -Include *.jpg, *.jpeg, *.png, *.webp, *.gif, *.bmp |
    Copy-Item -Destination $destination -Force -ErrorAction Stop

Write-Host "Done!"
