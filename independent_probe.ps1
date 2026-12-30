$ErrorActionPreference='Stop'
$dir=Join-Path $PSScriptRoot "build/vehicle/independent"
$cadArgs='"{0}\pairs.ldr" --libpath "C:\Program Files\LeoCAD\library.bin" --export-wavefront "{0}\pairs.obj"' -f $dir
$proc=Start-Process -FilePath 'C:\Program Files\LeoCAD\LeoCAD.exe' -ArgumentList $cadArgs -WorkingDirectory $dir -WindowStyle Hidden -Wait -PassThru -RedirectStandardOutput "$dir/probes.log" -RedirectStandardError "$dir/probes.err"
if ($proc.ExitCode -or (Get-Content "$dir/probes.err")) {throw 'See probes.err'}
Add-Type -Path "$PSScriptRoot/MeshReview.cs" -CompilerOptions '/optimize'
[MeshReview]::Run("$dir/pairs.ldr","$dir/pairs.obj","$dir/mesh")
Get-Content "$dir/mesh-pairs.csv" -Head 10
