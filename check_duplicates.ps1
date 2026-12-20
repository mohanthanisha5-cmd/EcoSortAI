
$root = ".\dataset\prepared_17class"
$report = ".\dataset\duplicate_report.csv"

Write-Host "Checking image duplicates..." -ForegroundColor Cyan

$records = Get-ChildItem $root -File -Recurse |
Where-Object {
    $_.Extension.ToLower() -in @(".jpg", ".jpeg", ".png", ".bmp")
} |
ForEach-Object {
    $hash = (Get-FileHash $_.FullName -Algorithm SHA256).Hash

    [PSCustomObject]@{
        Category = Split-Path $_.DirectoryName -Leaf
        FileName = $_.Name
        Hash = $hash
        Path = $_.FullName
    }
}

$duplicates = $records |
Group-Object Hash |
Where-Object { $_.Count -gt 1 }

$duplicateRows = foreach ($group in $duplicates) {
    foreach ($item in $group.Group) {
        $item
    }
}

$duplicateRows | Export-Csv $report -NoTypeInformation

$crossCategory = 0

foreach ($group in $duplicates) {
    $categories = @($group.Group.Category | Sort-Object -Unique)

    if ($categories.Count -gt 1) {
        $crossCategory++
    }
}

Write-Host "`nTotal images checked: $($records.Count)"
Write-Host "Duplicate groups: $($duplicates.Count)"
Write-Host "Cross-category duplicate groups: $crossCategory"
Write-Host "Duplicate report: $report" -ForegroundColor Green
