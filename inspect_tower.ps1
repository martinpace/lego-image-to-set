# Run after installation of LeoCAD with its bundled parts library.
$ErrorActionPreference = 'Stop'
$application = 'C:\Program Files\LeoCAD\LeoCAD.exe'
$library = 'C:\Program Files\LeoCAD\library.bin'
$model = Join-Path $PSScriptRoot 'build\tower.ldr'
$folder = Join-Path $PSScriptRoot ('build\review-' + (Get-Date -Format yyyyMMdd-HHmmss))
Get-FileHash $model,$library,$application | Format-List Path,Hash
New-Item -ItemType Directory -Path $folder | Out-Null
function Export-TowerView($name, $options) {
    $arguments = '"{0}" --libpath "{1}" {2} "{3}"' -f $model,$library,$options,(Join-Path $folder $name)
    $result = Start-Process -FilePath $application -ArgumentList $arguments -WorkingDirectory $folder -WindowStyle Hidden -Wait -PassThru -RedirectStandardError "$folder\$name.err" -RedirectStandardOutput "$folder\$name.log"
    if ($result.ExitCode -ne 0 -or !(Test-Path "$folder\$name")) {
        throw "Export failed for $name. See $folder"
    }
}
Export-TowerView 'parts.csv' '--export-csv'
Get-Content "$folder\parts.csv"
$expected = Import-Csv "$PSScriptRoot\build\inventory.csv" | ForEach-Object {
    '{0},{1},{2}' -f $_.ldraw_file,$_.ldraw_color,$_.quantity
}
$actual = Import-Csv "$folder\parts.csv" | ForEach-Object {
    '{0},{1},{2}' -f $_.'Part ID',$_.'Color Code',$_.Quantity
}
if (Compare-Object $expected $actual) { throw 'LeoCAD inventory mismatch' }
Export-TowerView 'tower.png' '--camera-angles 24 35 --orthographic -w 560 -h 800 --image'
Export-TowerView 'front.png' '--viewpoint front --orthographic -w 320 -h 800 --image'
Export-TowerView 'side.png' '--viewpoint right --orthographic -w 320 -h 800 --image'
Export-TowerView 'top.png' '--viewpoint top --orthographic -w 400 -h 400 --image'
Get-ChildItem $folder | Select-Object Name,Length
Write-Output $folder
