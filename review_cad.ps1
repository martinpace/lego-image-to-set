param([ValidatePattern('^[a-f0-9]{16}$')][string]$Study,[switch]$RefineryV2,[switch]$RefineryV3,[switch]$RefineryV3P,[switch]$RadialViews,[switch]$House)
$ErrorActionPreference='Stop'
$dir=Join-Path $PSScriptRoot 'output\barracks-v3-review'
$work=Join-Path $PSScriptRoot 'build\pipeline\barracks-v3-review'
if ($Study) {
    $dir=Join-Path $PSScriptRoot "build\supports\$Study"
    $work=$dir
}
New-Item -ItemType Directory -Force -Path $work | Out-Null
if ($RefineryV2 -or $RefineryV3 -or $RefineryV3P) {
    $dir=Join-Path $PSScriptRoot 'build\pipeline\refinery-v2'
    if ($RefineryV3){$dir=Join-Path $PSScriptRoot 'build/pipeline/refinery-v3'}
    if ($RefineryV3P){$dir=Join-Path $PSScriptRoot 'build/pipeline/refinery-v3p'}
    $work=$dir
}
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
if ($House) {
    Export-StudyView $dir hero.png '--camera-angles 16 -161 -w 1600 -h 1200 --image'
    Export-StudyView $dir plan.png '--viewpoint top --orthographic -w 1400 -h 1400 --image'
    Export-StudyView $dir reverse.png '--camera-angles 28 38 --orthographic -w 1600 -h 1200 --image'
    Export-StudyView $dir front.png '--camera-angles 4 180 --orthographic -w 1800 -h 950 --image'
} elseif ($RefineryV2 -or $RefineryV3 -or $RefineryV3P -or $RadialViews) {
    Export-StudyView $dir hero.png '--camera-angles 20 -143 -w 1600 -h 1200 --image'
    Export-StudyView $dir plan.png '--viewpoint top --orthographic -w 1400 -h 1400 --image'
    Export-StudyView $dir reverse.png '--camera-angles 28 38 -w 1600 -h 1200 --image'
} elseif ((Test-Path "$dir\features.json") -and (Get-Content "$dir\features.json" -Raw | ConvertFrom-Json).family -eq 'radial') {
    Export-StudyView $dir hero.png '--camera-angles 22 -143 -w 1450 -h 1100 --image'
    Export-StudyView $dir plan.png '--viewpoint top --orthographic -w 1000 -h 1000 --image'
} else {
    Export-StudyView $dir hero.png '--camera-angles 18 -158 -w 1800 -h 1350 --image'
}
if ($House -and (Test-Path "$dir/renders.json")){
    $old=Get-Content "$dir/renders.json" -Raw | ConvertFrom-Json
    if ($old.'scene.obj' -eq $hashes['scene.obj'] -and $old.'studio-1920.png' -and (Get-FileHash "$dir/studio-1920.png").Hash -eq $old.'studio-1920.png') {
        $hashes['studio-1920.png']=$old.'studio-1920.png'
    }
}
$hashes | ConvertTo-Json | Set-Content "$dir\renders.json" -Encoding ascii
