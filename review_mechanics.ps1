param([Parameter(Mandatory)][ValidatePattern('^[a-f0-9]{16}$')][string]$Study)
$ErrorActionPreference='Stop'
$dir=Join-Path $PSScriptRoot "build/mechanics/$Study"
$doc=Get-Content "$dir/frames.json" -Raw | ConvertFrom-Json
if ((Get-FileHash "$dir/probes.ldr").Hash -ne $doc.sha256){throw 'Changed probes'}
$cadArgs='"{0}\probes.ldr" --libpath "C:\Program Files\LeoCAD\library.bin" --export-wavefront "{0}\probes.obj"' -f $dir
$proc=Start-Process -FilePath 'C:\Program Files\LeoCAD\LeoCAD.exe' -ArgumentList $cadArgs -WorkingDirectory $dir -WindowStyle Hidden -Wait -PassThru -RedirectStandardOutput "$dir/probes.log" -RedirectStandardError "$dir/probes.err"
if ($proc.ExitCode -or (Get-Content "$dir/probes.err")) {throw 'See probes.err'}
Add-Type -Path "$PSScriptRoot/MeshReview.cs" -CompilerOptions '/optimize'
[MeshReview]::Run("$dir/probes.ldr","$dir/probes.obj","$dir/mesh")
$hashes=@{}
foreach ($file in 'probes.ldr','frames.json','probes.obj','mesh-points.csv','mesh-pairs.csv','mesh-bounds.csv') {
    $hashes[$file]=(Get-FileHash "$dir/$file").Hash
}
$hashes | ConvertTo-Json | Set-Content "$dir/scan.json" -Encoding ascii
