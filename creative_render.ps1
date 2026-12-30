param([Parameter(Mandatory)][ValidatePattern('^[a-f0-9]{64}$')][string]$Key,[switch]$Car)
$ErrorActionPreference='Stop'
$dir=Join-Path $PSScriptRoot ("build/concepts/"+$Key.Substring(0,16))
if ((Get-FileHash "$dir/model.ldr").Hash -ne $Key) {throw 'changed CAD file'}
$camera=if ($Car) {"600 -680 -540 0 -40 300"} else {"950 -1400 2000 0 -200 100"}
$options=@{'hero.png'="--camera-position-ldraw $camera 0 -1 0 --fov 27 -w 1440 -h 990 --image";'parts.csv'='--export-csv'}
$hashes=@{}
foreach ($name in $options.Keys) {
    $cadArgs='"{0}\model.ldr" --libpath "C:\Program Files\LeoCAD\library.bin" {1} "{0}\{2}"' -f $dir,$options[$name],$name
    $proc=Start-Process -FilePath 'C:\Program Files\LeoCAD\LeoCAD.exe' -ArgumentList $cadArgs -WorkingDirectory $dir -WindowStyle Hidden -Wait -PassThru -RedirectStandardOutput "$dir\$name.log" -RedirectStandardError "$dir\$name.err"
    if ($proc.ExitCode -or (Get-Content "$dir\$name.err")) {throw "See $dir\$name.err"}
    $hashes[$name]=(Get-FileHash "$dir/$name").Hash
}
$hashes['model.ldr']=(Get-FileHash "$dir/model.ldr").Hash
$hashes | ConvertTo-Json | Set-Content "$dir/views.json" -Encoding ascii
