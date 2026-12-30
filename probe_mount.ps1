param([Parameter(Mandatory)][ValidatePattern('^[a-f0-9]{16}$')][string]$Study)
$ErrorActionPreference='Stop'
$dir=Join-Path $PSScriptRoot "build/refinement/$Study"
$base=Get-Content "$dir/baseline.ldr" | Select-Object -Last 7
$other=Get-Content "$dir/scene/model.ldr" | Select-Object -Last 7
$rows=@("0 Horse interface probes")
foreach ($i in 0..2) {
    $group=if ($i -eq 1) {$other} else {$base}
    foreach ($row in $group) {
        $r=$row.Split(" ")
        $r[2]=[int]$r[2]+500+200*$i
        if ($i -eq 2 -and $r[14] -in '10509p02.dat','4491b.dat') {
            $r[4]=[int]$r[4]-1
            if ($r[14] -eq '10509p02.dat') {$r[14]='4493c01.dat'}
        }
        $rows+=($r -join ' ')
    }
}
$rows | Set-Content "$dir/probe.ldr" -Encoding ascii
$cadArgs='"{0}\probe.ldr" --libpath "C:\Program Files\LeoCAD\library.bin" --export-wavefront "{0}\probe.obj"' -f $dir
$proc=Start-Process -FilePath 'C:\Program Files\LeoCAD\LeoCAD.exe' -ArgumentList $cadArgs -WorkingDirectory $dir -WindowStyle Hidden -Wait -PassThru -RedirectStandardOutput "$dir/probe.log" -RedirectStandardError "$dir/probe.err"
if ($proc.ExitCode -or (Get-Content "$dir/probe.err")) {throw 'See probe.err'}
Add-Type -Path "$PSScriptRoot/MeshReview.cs" -CompilerOptions '/optimize'
[MeshReview]::Run("$dir/probe.ldr","$dir/probe.obj","$dir/probe")
Import-Csv "$dir/probe-pairs.csv" | Where-Object {[int]$_.crossings -gt 0}
