param([ValidatePattern('^[0-9a-f]{64}$')][string]$Key,[ValidateSet("gathering","backyard12","courtyard12","composition")][string]$Folder="gathering")
$ErrorActionPreference='Stop'
Add-Type -Path "$PSScriptRoot/MeshReview.cs" -CompilerOptions '/optimize'
$dir="$PSScriptRoot/build/parts/$Key"
$prefix="$PSScriptRoot/build/$Folder/sweep"
[MeshReview]::Run("$dir/model.ldr","$dir/model.obj",$prefix,"$prefix.csv")
