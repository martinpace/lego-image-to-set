param([Parameter(Mandatory)][ValidatePattern('^[a-f0-9]{16}$')][string]$Study)
$ErrorActionPreference='Stop'
$dir=Join-Path $PSScriptRoot "build/vehicle/$Study"
$doc=Get-Content "$dir/study.json" -Raw | ConvertFrom-Json
if ((Get-FileHash "$dir/model.ldr").Hash -ne $doc.choices[0].sha256){throw 'Changed model'}
$hashes=@{}
$options=@{'hero.png'='--camera-angles 16 33 -w 1600 -h 1080 --image';'side.png'='--camera-angles 5 84 -w 1600 -h 900 --image';'parts.csv'='--export-csv';'model.obj'='--export-wavefront';'cabin.png'='--camera-angles 55 25 -w 1200 -h 900 --image';'rear.png'='--camera-angles 20 145 -w 1280 -h 900 --image'}
if ($doc.revision -ge 2) {
    $options['matched.png']='--camera-angles 16 38 -w 1600 -h 1080 --image'
    $options['cabin.obj']='--export-wavefront'
    $options['roof.png']='--camera-angles 28 33 -w 900 -h 600 --image'
}
if ($doc.revision -eq 4) {
    $options['fit.obj']='--export-wavefront'
    $options['matched.png']='--camera-angles 14 34 -w 1600 -h 1080 --image'
}
if ($doc.revision -ge 3) {
    $options['gear.png']='--camera-angles 28 33 -w 1200 -h 850 --image'
}
foreach ($name in $options.Keys) {
    $inputName=if ($name.StartsWith('cabin.')) {'cabin'} elseif ($name -eq 'roof.png') {'roof'} elseif ($name -eq 'gear.png') {'gear'} elseif ($name -eq 'fit.obj') {'fit'} else {'model'}
    $cadArgs='"{0}\{3}.ldr" --libpath "C:\Program Files\LeoCAD\library.bin" {1} "{0}\{2}"' -f $dir,$options[$name],$name,$inputName
    $proc=Start-Process -FilePath 'C:\Program Files\LeoCAD\LeoCAD.exe' -ArgumentList $cadArgs -WorkingDirectory $dir -WindowStyle Hidden -Wait -PassThru -RedirectStandardOutput "$dir/$name.log" -RedirectStandardError "$dir/$name.err"
    if ($proc.ExitCode -or (Get-Content "$dir/$name.err")) {throw "See $name.err"}
    $hashes[$name]=(Get-FileHash "$dir/$name").Hash
}
Add-Type -Path "$PSScriptRoot/MeshReview.cs" -CompilerOptions '/optimize'
[MeshReview]::Run("$dir/model.ldr","$dir/model.obj","$dir/mesh")
if ($doc.revision -eq 4) {
    [MeshReview]::Run("$dir/fit.ldr","$dir/fit.obj","$dir/fit")
    foreach ($f in 'fit.ldr','fit-pairs.csv','gear.ldr') {$hashes[$f]=(Get-FileHash "$dir/$f").Hash}
    Import-Csv "$dir/fit-pairs.csv" | Where-Object {[int]$_.crossings -gt 0} | Select-Object -First 15
}
if ($doc.revision -ge 2) {
    [MeshReview]::Run("$dir/cabin.ldr","$dir/cabin.obj","$dir/open")
    foreach ($f in 'cabin.ldr','roof.ldr','open-pairs.csv') {$hashes[$f]=(Get-FileHash "$dir/$f").Hash}
    Import-Csv "$dir/open-pairs.csv" | Where-Object {[int]$_.crossings -gt 0} | Select-Object -First 15
}
foreach ($name in 'model.ldr','mesh-pairs.csv','mesh-bounds.csv','mesh-points.csv') {
    $hashes[$name]=(Get-FileHash "$dir/$name").Hash
}
$hashes | ConvertTo-Json | Set-Content "$dir/exports.json" -Encoding ascii
Import-Csv "$dir/mesh-pairs.csv" | Where-Object {[int]$_.crossings -gt 0} | Select-Object -First 22
