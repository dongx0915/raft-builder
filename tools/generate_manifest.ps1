# Generates models/manifest.json with exact Raft native-scale (1 tile = 1.5 units) calibrations
$root = Split-Path $PSScriptRoot -Parent
$rep = Get-Content (Join-Path $root 'tools\model_report.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$RAFT_SCALE = [math]::Round(1.0 / 1.5, 4)

$baseExact = @('foundation','tri_foundation','reinforced','net','adv_net','floor','tri_floor','half_floor','pillar','half_pillar','roof_pyramid')
$edgeIds   = @('wall','half_wall','window','half_window','slope_wall','door','railing')

$overrides = @{
  ladder        = @{ cx=0; cz=0; offsetZ=-0.44 }
  lantern       = @{ cx=0; cz=0; offsetY=1.05; offsetZ=-0.42 }
  sign          = @{ cx=0; cz=0; rotY=180; offsetY=1.15; offsetZ=-0.42 }
  engine        = @{ cx=0.74; cz=1.61; rotY=270; scale=0.67; offsetY=0 }
  purifier_elec = @{ cx=0.05; cz=0.0;  rotY=180; scale=0.78; offsetY=0 }
  anchor        = @{ cx=-0.04; cz=0.25; offsetY=0 }
  adv_anchor    = @{ cx=0; cz=0; offsetY=0 }
  stair         = @{ rotY=180 }
  half_stair    = @{ rotY=180 }
  grill_adv     = @{ rotY=90; scale=0.64 }
  grill_elec    = @{ scale=0.64 }
  research      = @{ rotY=90; scale=0.82 }
  recycler      = @{ rotY=90; scale=0.60 }
  bed           = @{ rotY=90; scale=0.75 }
  water_tank    = @{ scale=0.42 }
  hammock       = @{ scale=0.56 }
  plot_md       = @{ scale=0.84 }
  plot_lg       = @{ scale=0.6667; offsetY=0.07 }
  half_floor    = @{ offsetY=-1.6 }
  throw_anchor  = @{ offsetY=0.14 }
  horiz_pillar  = @{ offsetY=1.52 }
  water_pipe    = @{ offsetY=0.16 }
  fuel_pipe     = @{ offsetY=0.16 }
  paint_mill    = @{ offsetY=0.54 }
  sofa          = @{ scale=0.80 }
  piano         = @{ scale=0.72 }
}

$models = [ordered]@{}
foreach ($p in $rep.PSObject.Properties) {
  $id = $p.Name; $v = $p.Value
  if (-not $v.ok) { continue }
  $glb = Join-Path $root "models\$id.glb"
  if (-not (Test-Path $glb)) { continue }
  $mn = $v.bbox.min; $mx = $v.bbox.max
  $cx = [math]::Round(($mn[0] + $mx[0]) / 2.0, 3)
  $cz = [math]::Round(($mn[2] + $mx[2]) / 2.0, 3)

  $cfg = [ordered]@{
    file    = "./models/$id.glb"
    size    = (Get-Item $glb).Length
    autoFit = $false
    scale   = $RAFT_SCALE
    rotY    = 0
    cx      = $cx
    cz      = $cz
    offsetX = 0
    offsetY = 0
    offsetZ = 0
  }

  if ($baseExact -contains $id) {
    $cfg.cx = 0; $cfg.cz = 0
  } elseif ($edgeIds -contains $id) {
    $cfg.cx = 0; $cfg.cz = 0; $cfg.offsetZ = -0.48
  }

  if ($overrides.ContainsKey($id)) {
    foreach ($k in $overrides[$id].Keys) { $cfg[$k] = $overrides[$id][$k] }
  }

  $models[$id] = $cfg
}

$manifest = [ordered]@{
  version = 6
  raftTileUnits = 1.5
  floorHeight = 1.6
  count = $models.Count
  models = $models
}
$outPath = Join-Path $root 'models\manifest.json'
$json = $manifest | ConvertTo-Json -Depth 5
[System.IO.File]::WriteAllText($outPath, $json, [System.Text.UTF8Encoding]::new($false))
Write-Host "Wrote $outPath ($($models.Count) models, UTF-8 no BOM)"
