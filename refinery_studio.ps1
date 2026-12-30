param([switch]$Preview,[switch]$V3,[switch]$V3P,[ValidatePattern('^[a-f0-9]{16}$')][string]$Study)
$ErrorActionPreference='Stop'
$dir=Join-Path $PSScriptRoot 'build/pipeline/refinery-v2'
if ($V3){$dir=Join-Path $PSScriptRoot 'build/pipeline/refinery-v3'}
if ($V3P){$dir=Join-Path $PSScriptRoot 'build/pipeline/refinery-v3p'}
if ($Study){$dir=Join-Path $PSScriptRoot "build/supports/$Study"}
$mesh=Join-Path $dir 'scene.obj'
$hashes=Get-Content "$dir/renders.json" -Raw | ConvertFrom-Json
if ((Get-FileHash $mesh).Hash -ne $hashes.'scene.obj' -or (Get-FileHash "$dir/model.ldr").Hash -ne $hashes.'model.ldr'){throw 'Stale model'}
Add-Type -Path "$PSScriptRoot/StudioView.cs" -CompilerOptions '/optimize'
$width=1920
$samples=64
if ($Preview){$width=640;$samples=4}
[StudioView]::Draw($mesh,"$dir/$width.rgb",$width,$samples,$true,[bool]$Study)
$python=Join-Path (Split-Path (Split-Path (Split-Path (Get-Command node).Source))) 'python/python.exe'
& $python -B -c "from PIL import Image;from pathlib import Path;out=Path(r'$dir');w=$width;Image.frombytes('RGB',(w,w*3//4),(out/'$width.rgb').read_bytes()).save(out/'studio-$width.png')"
if ($LASTEXITCODE){throw 'Image encoding failed'}
$hashes | Add-Member -Force -NotePropertyName "studio-$width.png" -NotePropertyValue (Get-FileHash "$dir/studio-$width.png").Hash
$hashes | ConvertTo-Json | Set-Content "$dir/renders.json" -Encoding ascii
