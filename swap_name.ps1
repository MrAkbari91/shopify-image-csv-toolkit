# Rotate numbered image names in each folder so 1 becomes the maximum value.
#
# This script finds files whose base names are purely numeric and renames them
# in descending order with wrap-around. For example, 1 becomes the maximum
# number and every other file is decremented by one.

$root = "D:\projects\luxica img\Rings"

if (-not (Test-Path -Path $root -PathType Container)) {
    Write-Host "[ERROR] Root folder does not exist: $root"
    exit 1
}

Get-ChildItem -Path $root -Directory -Recurse | ForEach-Object {
    $folder = $_.FullName
    $files = Get-ChildItem -Path $folder -File | Where-Object {
        $_.BaseName -match '^[0-9]+$'
    }

    if ($files.Count -le 0) {
        return
    }

    $max = ($files | ForEach-Object { [int]$_.BaseName } | Measure-Object -Maximum).Maximum

    # Rename files to a temporary prefix first to avoid collisions.
    foreach ($f in $files) {
        Rename-Item -Path $f.FullName -NewName ("tmp_" + $f.Name)
    }

    Get-ChildItem -Path $folder -File | Where-Object { $_.Name -like 'tmp_*' } | ForEach-Object {
        $num = [int]($_.BaseName -replace 'tmp_', '')

        if ($num -eq 1) {
            $new = $max
        } else {
            $new = $num - 1
        }

        Rename-Item -Path $_.FullName -NewName ($new.ToString() + $_.Extension)
    }
}

Write-Host "Done!"
