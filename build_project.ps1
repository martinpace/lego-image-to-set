param([ValidateSet('tower','chest','barracks','barracks-v2','barracks-v3','local')][string]$Project='barracks',[string]$Source)
$ErrorActionPreference='Stop'
Push-Location $PSScriptRoot
try {
    $runtime=Split-Path (Split-Path (Split-Path (Get-Command node).Source))
    $python=Join-Path $runtime 'python\python.exe'
    if ($Project -eq 'local') {
        python3.14.exe -B -S pipeline.py local --source $Source
    } else {
        python3.14.exe -B -S pipeline.py $Project
    }
    if ($LASTEXITCODE) {throw 'Model validation failed'}
    ./render_pipeline.ps1 $Project
    if ($Project -eq 'barracks-v3') {
        $dir=Join-Path $PSScriptRoot "build\pipeline\$Project"
        $meshHash=(Get-FileHash "$dir\scene.obj").Hash
        $rgb="$dir\$meshHash.rgb"
        if (!(Test-Path $rgb) -or (Get-Item $rgb).Length -ne 12960000) {
            Add-Type -Path ./StudioView.cs -CompilerOptions '/optimize'
            [StudioView]::Draw("$dir\scene.obj",$rgb,2400,64)
        }
        & $python -B studio_export.py
        if ($LASTEXITCODE) {throw 'Presentation render failed'}
    }
    & $python -B guide.py $Project
    if ($LASTEXITCODE) {throw 'Guide validation failed'}
    $folder="output\$Project"
    foreach ($item in 'model.ldr','hero.png','parts.csv','inventory.csv','steps.csv','validation.json','spans.json','procurement-review.csv','captions.json','renders.json') {
        Copy-Item -LiteralPath "build\pipeline\$Project\$item" -Destination $folder
    }
    if ($Project -eq 'barracks') {
        Copy-Item -LiteralPath 'BARRACKS.md','catalog-history.csv' -Destination $folder
    }
    if ($Project -eq 'barracks-v2') {
        Copy-Item -LiteralPath 'BARRACKS-V2.md','catalog-history.csv',"build\pipeline\$Project\front.png","build\pipeline\$Project\roof.png" -Destination $folder
    }
    if ($Project -eq 'barracks-v3') {
        Copy-Item -LiteralPath 'BARRACKS-V3.md','catalog-history.csv',"$dir\front.png","$dir\roof.png","$dir\studio.png" -Destination $folder
    }
    Compress-Archive -Path "$folder\*" -DestinationPath "build\$Project.zip" -Force
} finally {
    Pop-Location
}
