
$source = "C:\Users\HP\Downloads\archive (1)\balanced_waste_images"
$destination = "C:\Users\HP\EcoSortAI\dataset\prepared_17class"

$extensions = @(".jpg", ".jpeg", ".png", ".bmp")

# Prevent accidental overwriting
if (Test-Path $destination) {
    Write-Host "Destination already exists. Stop and inspect it first." -ForegroundColor Red
    exit
}

# Create destination
New-Item -ItemType Directory -Path $destination -Force | Out-Null

# Copy all 17 category folders
$categories = Get-ChildItem $source -Directory

foreach ($category in $categories) {

    $targetFolder = Join-Path $destination $category.Name
    New-Item -ItemType Directory -Path $targetFolder -Force | Out-Null

    # Copy images directly inside the category
    $files = Get-ChildItem $category.FullName -File

    foreach ($file in $files) {
        if ($extensions -contains $file.Extension.ToLower()) {
            Copy-Item -LiteralPath $file.FullName -Destination $targetFolder
        }
    }

    Write-Host "Copied category: $($category.Name)" -ForegroundColor Green
}

# Correct the two misplaced groups
$extraGroups = @(
    @{
        Source = "$source\Microwave\Battery"
        Target = "$destination\Battery"
        Prefix = "extra_battery_"
    },
    @{
        Source = "$source\Microwave\metal"
        Target = "$destination\metal"
        Prefix = "extra_metal_"
    }
)

foreach ($group in $extraGroups) {

    Get-ChildItem $group.Source -File -Recurse |
    Where-Object { $extensions -contains $_.Extension.ToLower() } |
    ForEach-Object {

        $newName = $group.Prefix + $_.Name
        $target = Join-Path $group.Target $newName

        Copy-Item -LiteralPath $_.FullName -Destination $target
    }
}

Write-Host "`n17-class dataset preparation completed!" -ForegroundColor Green
Write-Host "Location: $destination"
