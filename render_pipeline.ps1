param([ValidateSet('tower','chest','barracks','barracks-v2','barracks-v3','barracks-3ps','local')][string]$Project='barracks')
$ErrorActionPreference='Stop'
$dir=Join-Path $PSScriptRoot "build\pipeline\$Project"
$model=Join-Path $dir 'model.ldr'
$report=Get-Content "$dir\validation.json" -Raw | ConvertFrom-Json
if ((Get-FileHash $model).Hash -ne $report.sha256) {throw 'Unreviewed model change'}
$exe='C:\Program Files\LeoCAD\LeoCAD.exe'
function Export-ProjectCad($name,$options) {
    $cadArgs='"{0}" --libpath "C:\Program Files\LeoCAD\library.bin" {1} "{2}\{3}"' -f $model,$options,$dir,$name
    $proc=Start-Process -FilePath $exe -ArgumentList $cadArgs -WorkingDirectory $dir -WindowStyle Hidden -Wait -PassThru -RedirectStandardOutput "$dir\$name.log" -RedirectStandardError "$dir\$name.err"
    if ($proc.ExitCode -or (Get-Content "$dir\$name.err")) {throw "See $dir\$name.err"}
}
Export-ProjectCad 'parts.csv' '--export-csv'
$expected=Import-Csv "$dir\inventory.csv" | ForEach-Object { '{0},{1},{2}' -f $_.ldraw_file,$_.ldraw_color,$_.quantity }
$actual=Import-Csv "$dir\parts.csv" | ForEach-Object { '{0},{1},{2}' -f $_.'Part ID',$_.'Color Code',$_.Quantity }
$diff=Compare-Object $expected $actual
if ($diff) { $diff;throw 'Inventory mismatch' }
if ($report.steps -eq 1) {
    Export-ProjectCad 'step01.png' "--camera-angles 33 -155 --orthographic -w 1200 -h 1200 --image"
} else {
    Export-ProjectCad 'step.png' "-f 1 -t $($report.steps) --camera-angles 33 -155 --orthographic -w 1200 -h 1200 --image"
}
if ($Project -in 'barracks-v2','barracks-v3','barracks-3ps') {
    Export-ProjectCad 'hero.png' '--camera-angles 18 -158 -w 1800 -h 1350 --image'
    Export-ProjectCad 'front.png' '--viewpoint back --orthographic -w 1800 -h 880 --image'
    Export-ProjectCad 'roof.png' '--camera-angles 52 148 --orthographic -w 1600 -h 1600 --image'
} else {
    Export-ProjectCad 'hero.png' '--camera-angles 20 -155 -w 1600 -h 1200 --image'
}
$files=@(1..$report.steps | ForEach-Object {Get-Item ("$dir\step{0:d2}.png" -f $_)})
if ($files.Count -ne $report.steps) {throw 'Step count mismatch'}
$hashes=@{}
foreach ($file in $files) { $hashes[$file.Name]=(Get-FileHash $file.FullName).Hash }
$hashes['hero.png']=(Get-FileHash "$dir\hero.png").Hash
if ($Project -in 'barracks-v2','barracks-v3','barracks-3ps') {
    foreach ($view in 'front.png','roof.png') {$hashes[$view]=(Get-FileHash "$dir\$view").Hash}
}
$hashes['model.ldr']=$report.sha256
if ($Project -in 'barracks-v3','barracks-3ps') {
    Export-ProjectCad 'scene.obj' '--export-wavefront'
    $hashes['scene.obj']=(Get-FileHash "$dir\scene.obj").Hash
}
$hashes | ConvertTo-Json | Set-Content "$dir\renders.json"
Write-Output "Verified $Project inventory and $($files.Count) stages."
