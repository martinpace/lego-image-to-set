param([Parameter(Mandatory)][ValidatePattern('^[a-f0-9]{16}$')][string]$Study)
$ErrorActionPreference='Stop'
$dir=Join-Path $PSScriptRoot "build/resources/$Study"
$doc=Get-Content "$dir/study.json" -Raw | ConvertFrom-Json
$keys=@('40-20-FFF') + @($doc.scenarios.PSObject.Properties.Value.selected | Where-Object {$_} | Sort-Object -Unique)
$lines=Import-Csv "$dir/inventory.csv"
foreach ($key in $keys) {
    if ($key -notmatch '^[0-9]+-[0-9]+-[FL]+$'){throw 'Invalid option'}
    $model="$dir/$key.ldr"
    $row=$doc.candidates | Where-Object {$_.id -eq $key}
    if ((Get-FileHash $model).Hash -ne $row.sha256){throw 'Model changed'}
    foreach ($format in 'csv','png') {
        $options=if ($format -eq 'csv') {'--export-csv'} else {'--camera-angles 17 155 -w 1440 -h 960 --image'}
        $cadArgs='"{0}" --libpath "C:\Program Files\LeoCAD\library.bin" {1} "{2}\{3}.{4}"' -f $model,$options,$dir,$key,$format
        $proc=Start-Process -FilePath 'C:\Program Files\LeoCAD\LeoCAD.exe' -ArgumentList $cadArgs -WorkingDirectory $dir -WindowStyle Hidden -Wait -PassThru -RedirectStandardOutput "$dir\$key.log" -RedirectStandardError "$dir\$key.err"
        if ($proc.ExitCode -or (Get-Content "$dir\$key.err")) {throw "See $key.err"}
    }
    $expected=$lines | Where-Object {$_.candidate -eq $key} | ForEach-Object {"$($_.file) $($_.color) $($_.quantity)"}
    $actual=Import-Csv "$dir/$key.csv" | ForEach-Object {"$($_.'Part ID') $($_.'Color Code') $($_.Quantity)"}
    if (Compare-Object $expected $actual){throw 'Inventory mismatch'}
    Write-Output "$key verified"
}
