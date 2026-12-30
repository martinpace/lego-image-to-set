param([Parameter(Mandatory)][ValidatePattern('^[a-f0-9]{16}$')][string]$Study)
$ErrorActionPreference='Stop'
$dir=Join-Path $PSScriptRoot "build/vignette/$Study"
$model=Join-Path $dir "model.ldr"
$report=Get-Content "$dir/assembly.json" -Raw | ConvertFrom-Json
if ((Get-FileHash $model).Hash -ne $report.sha256){throw 'Model changed'}
function Export-AssemblyView($inputFile,$name,$options) {
    $cadArgs='"{0}" --libpath "C:\Program Files\LeoCAD\library.bin" {1} "{2}\{3}"' -f $inputFile,$options,$dir,$name
    $proc=Start-Process -FilePath 'C:\Program Files\LeoCAD\LeoCAD.exe' -ArgumentList $cadArgs -WorkingDirectory $dir -WindowStyle Hidden -Wait -PassThru -RedirectStandardOutput "$dir\$name.log" -RedirectStandardError "$dir\$name.err"
    if ($proc.ExitCode -or (Get-Content "$dir\$name.err")) {throw "See $name.err"}
}
Export-AssemblyView $model parts.csv '--export-csv'
Export-AssemblyView $model hero.png '--camera-angles 17 155 -w 1600 -h 1024 --image'
Export-AssemblyView $model plan.png '--viewpoint top --orthographic -w 1400 -h 1100 --image'
foreach ($i in 1..$report.modules.Count) {
    Export-AssemblyView "$dir/module-$i.ldr" "module-$i.png" '--camera-angles 23 -150 -w 760 -h 580 --image'
}
$expected=Import-Csv "$dir/inventory.csv" | ForEach-Object {"$($_.LDraw) $($_.Color) $($_.Quantity)"}
$actual=Import-Csv "$dir/parts.csv" | ForEach-Object {"$($_.'Part ID') $($_.'Color Code') $($_.Quantity)"}
if (Compare-Object $expected $actual){throw 'Inventory mismatch'}
"LeoCAD inventory reconciled for $($actual.Count) variants"
