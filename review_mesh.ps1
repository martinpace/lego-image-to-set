param([string[]]$Projects=@('barracks-v3','barracks-v3-review'),
      [ValidatePattern('^[a-f0-9]{16}$')][string]$Study)
$ErrorActionPreference='Stop'
Add-Type -Path "$PSScriptRoot\MeshReview.cs" -CompilerOptions '/optimize'
if ($Study) {$Projects=@($Study)}
foreach($name in $Projects){
    $dir=Join-Path $PSScriptRoot "output\$name"
    $work=Join-Path $PSScriptRoot "build\pipeline\$name"
    if ($name -in 'refinery-v2','refinery-v3','refinery-v3p') {$dir=$work}
    if ($Study) {
        $dir=Join-Path $PSScriptRoot "build\supports\$Study"
        $work=$dir
    }
    $hashes=Get-Content "$dir\renders.json" -Raw | ConvertFrom-Json
    if((Get-FileHash "$dir\model.ldr").Hash -ne $hashes.'model.ldr' -or
       (Get-FileHash "$work\scene.obj").Hash -ne $hashes.'scene.obj'){throw 'Stale mesh'}
    [MeshReview]::Run("$dir\model.ldr","$work\scene.obj","$work\mesh")
    $hashes.'scene.obj' | Set-Content "$work\checked.txt" -Encoding ascii
}
