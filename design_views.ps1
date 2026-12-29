$ErrorActionPreference='Stop'
$index=Get-Content "$PSScriptRoot/build/design-review/index.json" -Raw | ConvertFrom-Json
foreach ($entry in $index.PSObject.Properties) {
    Write-Output $entry.Name
    & "$PSScriptRoot/review_cad.ps1" -Study $entry.Value -RadialViews
    & "$PSScriptRoot/review_mesh.ps1" -Study $entry.Value
}
