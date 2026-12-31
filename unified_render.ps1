param([Parameter(Mandatory)][ValidatePattern('^[a-f0-9]{64}$')][string]$Key,[ValidateSet("views","roadviews")][string]$Cache="views")
$ErrorActionPreference='Stop'
$dir=Join-Path $PSScriptRoot "build/unified/$Cache/$Key"
$model=Join-Path $dir 'model.ldr'
if ((Get-FileHash $model).Hash -ne $Key) {throw 'CAD input drift'}
$steps=1+@(Select-String -LiteralPath $model -Pattern '^0 STEP$').Count
$az=if ((Get-Content $model -First 1) -eq '0 Vignette') {150} else {34}
function Export-ReviewAsset($name,$options) {
    $cadArgs='"{0}" --libpath "C:\Program Files\LeoCAD\library.bin" {1} "{2}\{3}"' -f $model,$options,$dir,$name
    $proc=Start-Process -FilePath 'C:\Program Files\LeoCAD\LeoCAD.exe' -ArgumentList $cadArgs -WorkingDirectory $dir -WindowStyle Hidden -Wait -PassThru -RedirectStandardOutput "$dir\$name.log" -RedirectStandardError "$dir\$name.err"
    if ($proc.ExitCode -or (Get-Content "$dir\$name.err")) {throw "See $dir\$name.err"}
}
Export-ReviewAsset 'parts.csv' '--export-csv'
$camera=if ($az -eq 150) {"950 -1400 2000 0 -200 100 0 -1 0"} else {"600 -680 -540 0 -40 300 0 -1 0"}
if ((Get-Content $model -First 1) -eq '0 Vignette Gathering') {$camera="140 -950 1870 0 -145 0 0 -1 0"}
if ((Get-Content $model -First 1) -eq '0 Vignette Roadside') {$camera="-1100 -340 155 0 -75 300 0 -1 0"}
if ((Get-Content $model -First 1) -eq '0 Vignette Roadside Left') {$camera="1100 -340 155 0 -75 300 0 -1 0"}
$header=Get-Content $model -First 1
if ($header -match '^0 Vignette (?:GT|Utility) (-?\d+(?: -?\d+){5})$') {$camera=$Matches[1]+" 0 -1 0"}
Export-ReviewAsset 'hero.png' "--camera-position-ldraw $camera --fov 27 -w 1400 -h 960 --image"
Export-ReviewAsset 'step.png' "-f 1 -t $steps --camera-position-ldraw $camera --fov 27 --highlight-color 00A7C6 -w 1200 -h 820 --image"
if ((Get-FileHash $model).Hash -ne $Key) {throw 'CAD input drift'}

