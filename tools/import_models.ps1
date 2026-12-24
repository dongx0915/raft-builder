# Copies mapped Raft prefab GLBs into ./models/<item_id>.glb
# Usage: powershell -ExecutionPolicy Bypass -File tools\import_models.ps1 [-MaxPriority 1|2] [-DryRun]
param([int]$MaxPriority = 2, [switch]$DryRun)
$root = Split-Path $PSScriptRoot -Parent
$map = Get-Content (Join-Path $root 'model_map.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$src = $map.sourceRoot
$out = Join-Path $root 'models'
New-Item -ItemType Directory -Force $out | Out-Null
$index = @{}
Get-ChildItem $src -Recurse -File -Filter *.glb | ForEach-Object { if (-not $index.ContainsKey($_.BaseName)) { $index[$_.BaseName] = $_.FullName } }
$ok = 0; $missing = @(); $totalKB = 0
foreach ($p in $map.items.PSObject.Properties) {
  $id = $p.Name; $e = $p.Value
  if ($e.priority -gt $MaxPriority) { continue }
  $f = $index[$e.prefab]
  if (-not $f) { $missing += "$id ($($e.prefab))"; continue }
  $kb = [int]((Get-Item $f).Length / 1KB); $totalKB += $kb
  Write-Host ("{0,-16} <- {1} ({2} KB)" -f $id, $e.prefab, $kb)
  if (-not $DryRun) { Copy-Item $f (Join-Path $out "$id.glb") -Force }
  $ok++
}
Write-Host "copied=$ok totalMB=$([math]::Round($totalKB/1024,1)) missing=$($missing.Count)"
$missing | ForEach-Object { Write-Host "MISSING: $_" }
