param([Parameter(Mandatory)][ValidatePattern('^[a-f0-9]{64}$')][string]$Key,[switch]$Occupied)
$ErrorActionPreference='Stop'
$dir=Join-Path $PSScriptRoot "build/parts/$Key"
if ((Get-FileHash "$dir/model.ldr").Hash -ne $Key) {throw 'Changed model'}
Add-Type -Path "$PSScriptRoot/MeshReview.cs" -CompilerOptions '/optimize'
$names=@('model')
if ($Occupied) {$names+='fit'}
$hashes=@{}
foreach ($name in $names) {
    $cadArgs='"{0}\{1}.ldr" --libpath "C:\Program Files\LeoCAD\library.bin" --export-wavefront "{0}\{1}.obj"' -f $dir,$name
    $proc=Start-Process -FilePath 'C:\Program Files\LeoCAD\LeoCAD.exe' -ArgumentList $cadArgs -WorkingDirectory $dir -WindowStyle Hidden -Wait -PassThru -RedirectStandardOutput "$dir\$name.log" -RedirectStandardError "$dir\$name.err"
    if ($proc.ExitCode -or (Get-Content "$dir\$name.err")) {throw "See $dir\$name.err"}
    [MeshReview]::Run("$dir/$name.ldr","$dir/$name.obj","$dir/$name")
    foreach ($ext in '.ldr','.obj','-bounds.csv','-pairs.csv') {$hashes[$name+$ext]=(Get-FileHash "$dir/$name$ext").Hash}
}
$hashes | ConvertTo-Json | Set-Content "$dir/exports.json" -Encoding ascii
