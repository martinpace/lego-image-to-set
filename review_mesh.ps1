$ErrorActionPreference='Stop'
Add-Type -Path "$PSScriptRoot\MeshReview.cs" -CompilerOptions '/optimize'
foreach($name in 'barracks-v3','barracks-v3-review'){
    $dir=Join-Path $PSScriptRoot "output\$name"
    $work=Join-Path $PSScriptRoot "build\pipeline\$name"
    $hashes=Get-Content "$dir\renders.json" -Raw | ConvertFrom-Json
    if((Get-FileHash "$dir\model.ldr").Hash -ne $hashes.'model.ldr' -or
       (Get-FileHash "$work\scene.obj").Hash -ne $hashes.'scene.obj'){throw 'Stale mesh'}
    [MeshReview]::Run("$dir\model.ldr","$work\scene.obj","$work\mesh")
    $hashes.'scene.obj' | Set-Content "$work\checked.txt" -Encoding ascii
}
