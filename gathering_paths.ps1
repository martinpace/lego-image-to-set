param([ValidatePattern('^[0-9a-f]{64}$')][string]$Key)
$ErrorActionPreference='Stop'
Add-Type -Path "$PSScriptRoot/MeshReview.cs" -CompilerOptions '/optimize'
$dir="$PSScriptRoot/build/parts/$Key"
$prefix="$PSScriptRoot/build/gathering/sweep"
[MeshReview]::Run("$dir/model.ldr","$dir/model.obj",$prefix,"$prefix.csv")
