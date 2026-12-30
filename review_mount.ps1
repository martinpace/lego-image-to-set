param([Parameter(Mandatory)][ValidatePattern('^[a-f0-9]{16}$')][string]$Study)
$ErrorActionPreference='Stop'
$dir=Join-Path $PSScriptRoot "build/mechanics/$Study"
$doc=Get-Content "$dir/motion.json" -Raw | ConvertFrom-Json
$hashes=@{}
foreach ($file in 'model','mount') {
    if ((Get-FileHash "$dir/$file.ldr").Hash -ne $doc.$file){throw 'Changed CAD'}
    $options=@{'png'='--camera-angles 18 150 -w 1440 -h 960 --image';'csv'='--export-csv'}
    if ($file -eq 'model') {$options['obj']='--export-wavefront'}
    foreach ($ext in $options.Keys) {
        $cadArgs='"{0}\{1}.ldr" --libpath "C:\Program Files\LeoCAD\library.bin" {2} "{0}\{1}.{3}"' -f $dir,$file,$options[$ext],$ext
        $proc=Start-Process -FilePath 'C:\Program Files\LeoCAD\LeoCAD.exe' -ArgumentList $cadArgs -WorkingDirectory $dir -WindowStyle Hidden -Wait -PassThru -RedirectStandardOutput "$dir/$file.log" -RedirectStandardError "$dir/$file.err"
        if ($proc.ExitCode -or (Get-Content "$dir/$file.err")) {throw "See $file.err"}
        $hashes["$file.$ext"]=(Get-FileHash "$dir/$file.$ext").Hash
    }
}
Add-Type -Path "$PSScriptRoot/MeshReview.cs" -CompilerOptions '/optimize'
[MeshReview]::Run("$dir/model.ldr","$dir/model.obj","$dir/static")
foreach ($name in 'static-pairs.csv','static-bounds.csv','model.ldr','mount.ldr','motion.json') {
    $hashes[$name]=(Get-FileHash "$dir/$name").Hash
}
$hashes | ConvertTo-Json | Set-Content "$dir/exports.json" -Encoding ascii
Import-Csv "$dir/static-pairs.csv" | Where-Object {[int]$_.crossings -gt 0}
