param([ValidatePattern('^[0-9a-f]{64}$')][string]$Key,[ValidateSet('Slipstream','Lamplight')][string]$Name)
$ErrorActionPreference='Stop'
Add-Type -Path "$PSScriptRoot/MeshReview.cs" -CompilerOptions '/optimize'
$inputDir="$PSScriptRoot/build/parts/$Key"
$prefix="$PSScriptRoot/build/production/$Name/sweep"
[MeshReview]::Run("$inputDir/model.ldr","$inputDir/model.obj",$prefix,"$prefix.csv")
