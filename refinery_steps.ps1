param([switch]$V3,[switch]$V3P)
$ErrorActionPreference='Stop'
$d=Join-Path $PSScriptRoot 'build/pipeline/refinery-v2'
if ($V3){$d=Join-Path $PSScriptRoot 'build/pipeline/refinery-v3'}
if ($V3P){$d=Join-Path $PSScriptRoot 'build/pipeline/refinery-v3p'}
$r=Get-Content "$d/validation.json" -Raw | ConvertFrom-Json
if((Get-FileHash "$d/model.ldr").Hash -ne $r.sha256){throw 'Stale model'}
$argsCad='"{0}\model.ldr" --libpath "C:\Program Files\LeoCAD\library.bin" -f 1 -t {1} --camera-angles 33 -143 --orthographic -w 1200 -h 1200 --image "{0}\step.png"' -f $d,$r.steps
$proc=Start-Process -FilePath 'C:\Program Files\LeoCAD\LeoCAD.exe' -ArgumentList $argsCad -WorkingDirectory $d -WindowStyle Hidden -Wait -PassThru -RedirectStandardOutput "$d/steps.log" -RedirectStandardError "$d/steps.err"
if ($proc.ExitCode -or (Get-Content "$d/steps.err")){throw 'Step rendering failed'}
$hashes=@{'model.ldr'=$r.sha256}
foreach ($i in 1..$r.steps){
  $name="step{0:d2}.png" -f $i
  $hashes[$name]=(Get-FileHash "$d/$name").Hash
}
$hashes | ConvertTo-Json | Set-Content "$d/step-hashes.json" -Encoding ascii
