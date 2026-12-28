param([ValidatePattern('^[a-f0-9]{16}$')][string]$Study)
$ErrorActionPreference='Stop'
$dir=Join-Path $PSScriptRoot 'output\barracks-v3-review'
$work=Join-Path $PSScriptRoot 'build\pipeline\barracks-v3-review'
if ($Study) {
    $dir=Join-Path $PSScriptRoot "build\supports\$Study"
    $work=$dir
}
New-Item -ItemType Directory -Force -Path $work | Out-Null
$model=Join-Path $dir 'model.ldr'
$hash=(Get-FileHash $model).Hash
if($hash -ne (Get-Content "$dir\validation.json" -Raw|ConvertFrom-Json).sha256){throw 'Invalid model'}
$hashes=@{'model.ldr'=$hash}
function Export-StudyView($folder,$name,$options) {
    $cadArgs='"{0}" --libpath "C:\Program Files\LeoCAD\library.bin" {1} "{2}\{3}"' -f $model,$options,$folder,$name
    $proc=Start-Process -FilePath 'C:\Program Files\LeoCAD\LeoCAD.exe' -ArgumentList $cadArgs -WorkingDirectory $work -WindowStyle Hidden -Wait -PassThru -RedirectStandardOutput "$work\$name.log" -RedirectStandardError "$work\$name.err"
    if ($proc.ExitCode -or (Get-Content "$work\$name.err")) {throw "See $work\$name.err"}
    $hashes[$name]=(Get-FileHash "$folder\$name").Hash
}
Export-StudyView $dir parts.csv '--export-csv'
Export-StudyView $work scene.obj '--export-wavefront'
Export-StudyView $dir hero.png '--camera-angles 18 -158 -w 1800 -h 1350 --image'
$hashes | ConvertTo-Json | Set-Content "$dir\renders.json" -Encoding ascii
