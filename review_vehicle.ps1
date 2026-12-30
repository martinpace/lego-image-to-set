param([Parameter(Mandatory)][ValidatePattern('^[a-f0-9]{16}$')][string]$Study)
$ErrorActionPreference='Stop'
$dir=Join-Path $PSScriptRoot "build/vehicle/$Study"
$doc=Get-Content "$dir/study.json" -Raw | ConvertFrom-Json
if ((Get-FileHash "$dir/model.ldr").Hash -ne $doc.choices[0].sha256){throw 'Changed model'}
$hashes=@{}
$options=@{'hero.png'='--camera-angles 16 33 -w 1600 -h 1080 --image';'side.png'='--camera-angles 5 84 -w 1600 -h 900 --image';'parts.csv'='--export-csv';'model.obj'='--export-wavefront';'cabin.png'='--camera-angles 55 25 -w 1200 -h 900 --image';'rear.png'='--camera-angles 20 145 -w 1280 -h 900 --image'}
foreach ($name in $options.Keys) {
    $inputName=if ($name -eq 'cabin.png') {'cabin'} else {'model'}
    $cadArgs='"{0}\{3}.ldr" --libpath "C:\Program Files\LeoCAD\library.bin" {1} "{0}\{2}"' -f $dir,$options[$name],$name,$inputName
    $proc=Start-Process -FilePath 'C:\Program Files\LeoCAD\LeoCAD.exe' -ArgumentList $cadArgs -WorkingDirectory $dir -WindowStyle Hidden -Wait -PassThru -RedirectStandardOutput "$dir/$name.log" -RedirectStandardError "$dir/$name.err"
    if ($proc.ExitCode -or (Get-Content "$dir/$name.err")) {throw "See $name.err"}
    $hashes[$name]=(Get-FileHash "$dir/$name").Hash
}
Add-Type -Path "$PSScriptRoot/MeshReview.cs" -CompilerOptions '/optimize'
[MeshReview]::Run("$dir/model.ldr","$dir/model.obj","$dir/mesh")
foreach ($name in 'model.ldr','mesh-pairs.csv','mesh-bounds.csv','mesh-points.csv') {
    $hashes[$name]=(Get-FileHash "$dir/$name").Hash
}
$hashes | ConvertTo-Json | Set-Content "$dir/exports.json" -Encoding ascii
Import-Csv "$dir/mesh-pairs.csv" | Where-Object {[int]$_.crossings -gt 0} | Select-Object -First 22
