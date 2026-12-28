param([ValidateSet(1,2,3,4)][int]$Revision=4)
# Run after installation of LeoCAD with its bundled parts library.
$ErrorActionPreference = 'Stop'
$application = 'C:\Program Files\LeoCAD\LeoCAD.exe'
$library = 'C:\Program Files\LeoCAD\library.bin'
$model = Join-Path $PSScriptRoot "build\chest-v$Revision\chest.ldr"
$folder = Join-Path $PSScriptRoot ("build\chest-v$Revision\review-" + (Get-Date -Format yyyyMMdd-HHmmss))
Get-FileHash $model,$library,$application | Format-List Path,Hash
New-Item -ItemType Directory -Path $folder | Out-Null
function Export-ChestView($name, $options) {
    $arguments = '"{0}" --libpath "{1}" {2} "{3}"' -f $model,$library,$options,(Join-Path $folder $name)
    $result = Start-Process -FilePath $application -ArgumentList $arguments -WorkingDirectory $folder -WindowStyle Hidden -Wait -PassThru -RedirectStandardError "$folder\$name.err" -RedirectStandardOutput "$folder\$name.log"
    if ($result.ExitCode -ne 0 -or !(Test-Path "$folder\$name")) {
        throw "Export failed for $name. See $folder"
    }
}
Export-ChestView 'parts.csv' '--export-csv'
Get-Content "$folder\parts.csv"
$expected = Import-Csv "$PSScriptRoot\build\chest-v$Revision\inventory.csv" | ForEach-Object {
    '{0},{1},{2}' -f $_.ldraw_file,$_.ldraw_color,$_.quantity
}
$actual = Import-Csv "$folder\parts.csv" | ForEach-Object {
    '{0},{1},{2}' -f $_.'Part ID',$_.'Color Code',$_.Quantity
}
if (Compare-Object $expected $actual) { throw 'LeoCAD inventory mismatch' }
Export-ChestView 'chest.png' '--camera-angles 23 145 --orthographic -w 720 -h 720 --image'
Export-ChestView 'front.png' '--viewpoint back --orthographic -w 500 -h 500 --image'
Export-ChestView 'side.png' '--viewpoint right --orthographic -w 500 -h 500 --image'
Export-ChestView 'top.png' '--viewpoint top --orthographic -w 400 -h 400 --image'
Get-ChildItem $folder | Select-Object Name,Length
Write-Output $folder

