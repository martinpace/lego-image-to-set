param([Parameter(Mandatory)][ValidatePattern('^[a-f0-9]{16}$')][string]$Study)
$ErrorActionPreference='Stop'
$dir=Join-Path $PSScriptRoot "build/refinement/$Study"
$doc=Get-Content "$dir/results.json" -Raw | ConvertFrom-Json
$key=$doc.winner
if ($key -notmatch '^(baseline|r[0-9]+-[a-z]+)$'){throw 'Invalid revision'}
Add-Type -Path "$PSScriptRoot/MeshReview.cs" -CompilerOptions '/optimize'
foreach ($kind in 'host','scene') {
    $folder=Join-Path $dir $kind
    New-Item -ItemType Directory -Force -Path $folder | Out-Null
    $file=if ($kind -eq 'host') {"$key-host.ldr"} else {"$key.ldr"}
    $expected=if ($kind -eq 'host') {$doc.results.$key.host_sha256} else {$doc.results.$key.sha256}
    if ((Get-FileHash "$dir/$file").Hash -ne $expected){throw 'Stale CAD'}
    $model=Join-Path $folder model.ldr
    Copy-Item -LiteralPath "$dir/$file" -Destination $model
    $hashes=@{'model.ldr'=$expected}
    $options=@{'parts.csv'='--export-csv';'scene.obj'='--export-wavefront';'hero.png'='--camera-angles 16 158 -w 1600 -h 1024 --image'}
    foreach ($name in $options.Keys) {
        $cadArgs='"{0}" --libpath "C:\Program Files\LeoCAD\library.bin" {1} "{2}\{3}"' -f $model,$options[$name],$folder,$name
        $proc=Start-Process -FilePath 'C:\Program Files\LeoCAD\LeoCAD.exe' -ArgumentList $cadArgs -WorkingDirectory $folder -WindowStyle Hidden -Wait -PassThru -RedirectStandardOutput "$folder/$name.log" -RedirectStandardError "$folder/$name.err"
        if ($proc.ExitCode -or (Get-Content "$folder/$name.err")) {throw "See $name.err"}
        $hashes[$name]=(Get-FileHash "$folder/$name").Hash
    }
    $hashes | ConvertTo-Json | Set-Content "$folder/renders.json" -Encoding ascii
    [MeshReview]::Run($model,"$folder/scene.obj","$folder/mesh")
    $hashes['scene.obj'] | Set-Content "$folder/checked.txt" -Encoding ascii
    Import-Csv "$folder/mesh-pairs.csv" | Where-Object {[int]$_.crossings -gt 0} | Select-Object -First 10
}
