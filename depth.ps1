param([string]$Folder)
$ErrorActionPreference='Stop'
Add-Type -Path "$PSScriptRoot/PhotoDepth.cs" -CompilerOptions '/optimize'
foreach ($f in Get-ChildItem -LiteralPath $Folder -Filter '*.bin') {
    [PhotoDepth]::Run($f.FullName,($f.FullName+'.raw'))
}
