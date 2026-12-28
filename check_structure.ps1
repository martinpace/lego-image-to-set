$ErrorActionPreference='Stop'
$dir='output/barracks-3ps'
New-Item -ItemType Directory -Force $dir | Out-Null
foreach ($f in 'model.ldr','inventory.csv','steps.csv','hero.png','roof.png','front.png','validation.json','renders.json','parts.csv','captions.json'){
 Copy-Item "build/pipeline/barracks-3ps/$f" $dir
}
.\review_mesh.ps1 -Projects barracks-3ps
python3.14.exe -B -S structure_check.py
if ($LASTEXITCODE){throw 'Structural audit failed'}
