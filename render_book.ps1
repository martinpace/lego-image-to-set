$ErrorActionPreference = 'Stop'
$dir = Join-Path $PSScriptRoot 'build\book'
$exe = 'C:\Program Files\LeoCAD\LeoCAD.exe'
$argsCAD = '"{0}\guide.ldr" --libpath "C:\Program Files\LeoCAD\library.bin" -f 1 -t 13 --camera-angles 32 145 --orthographic -w 1400 -h 1400 --image "{0}\view.png"' -f $dir
$p = Start-Process -FilePath $exe -ArgumentList $argsCAD -WindowStyle Hidden -WorkingDirectory $dir -RedirectStandardOutput "$dir\render.log" -RedirectStandardError "$dir\render.err" -Wait -PassThru
if ($p.ExitCode) { throw 'LeoCAD export failed' }
Get-Content "$dir\render.err"
Get-ChildItem "$dir\view*.png" | Select-Object Name,Length
