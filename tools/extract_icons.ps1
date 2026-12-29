# Extracts all 58 official Raft item/building icons into ./icons/<item_id>.png (128x128)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing

$root = Split-Path $PSScriptRoot -Parent
$assets = 'C:\Users\dongh\Downloads\AssetRipper_export_20261224_095508\Assets'
$texDir = Join-Path $assets 'Texture2D'
$sprDir = Join-Path $assets 'Sprite'
$outDir = Join-Path $root 'icons'
New-Item -ItemType Directory -Force $outDir | Out-Null

$buildingIcons = [ordered]@{
  foundation     = 'BuildingIcon_Foundation'
  tri_foundation = 'BuildingIcon_Foundation_Triangular'
  reinforced     = 'BuildingIcon_MetalFoundation'
  floor          = 'BuildingIcon_Floor'
  tri_floor      = 'BuildingIcon_Floor_Triangular'
  pillar         = 'BuildingIcon_Pillar'
  half_pillar    = 'BuildingIcon_HalfPillar'
  wall           = 'BuildingIcon_WoodWall'
  half_wall      = 'BuildingIcon_HalfWallWood'
  window         = 'BuildingIcon_WoodWindow'
  door           = 'BuildingIcon_DoorWood'
  railing        = 'BuildingIcon_FenceWood'
  ladder         = 'BuildingIcon_Ladder'
  roof           = 'BuildingIcon_RoofWood'
  roof_corner    = 'BuildingIcon_CornerRoofWood'
  stair          = 'BuildingIcon_Stair'
  half_stair     = 'BuildingIcon_HalfStair'
  half_floor     = 'BuildingIcon_RaisedFloor'
  half_window    = 'BuildingIcon_HalfWallWindowWood'
  horiz_pillar   = 'BuildingIcon_PillarHor'
  slope_wall     = 'BuildingIcon_SlopeWallWood'
  roof_pyramid   = 'BuildingIcon_TopRoofWood01'
}

$spriteIcons = [ordered]@{
  net             = 'Item_NetGathering'
  adv_net         = 'Item_NetGatheringT2'
  anchor          = 'Item_AnchorBig'
  adv_anchor      = 'Item_AnchorT3'
  engine          = 'Item_MotorWheel'
  purifier_elec   = 'Item_ElectricPurifier'
  lantern         = 'Item_Lantern'
  sign            = 'Item_Sign'
  sail            = 'Item_Sail'
  wheel           = 'Item_SteeringWheel'
  engine_ctrl     = 'ItemEngineControls'
  streamer        = 'Item_Vimpel'
  throw_anchor    = 'Item_AnchorSmall'
  purifier_simple = 'Item_Purifier1'
  purifier_adv    = 'Item_Purifier2'
  water_tank      = 'Item_WaterTank'
  grill_simple    = 'Item_GrillSmall'
  grill_adv       = 'Item_GrillBig'
  grill_elec      = 'Item_ElectrcGrill'
  cooking_pot     = 'Item_Pot'
  juicer          = 'Item_Juicer'
  smelter         = 'Item_Smelter'
  smelter_elec    = 'Item_SmelterT2'
  research        = 'Item_ResearchTable'
  recycler        = 'Item_Trasher'
  biofuel         = 'Item_BioRefiner'
  fuel_tank       = 'Item_FuelTank'
  charger         = 'Item_BatteryCharger'
  plot_sm         = 'Item_CropPlot'
  plot_md         = 'Item_CropplotMedium'
  plot_lg         = ([char]0x00CF) + 'tem_CropPlotBig'
  grass_plot      = 'Item_GrassPlot'
  sprinkler       = 'Item_Sprinkler'
  beehive         = 'Item_Beehive'
  chest_sm        = 'Item_Storage_Tiny'
  chest_md        = 'Item_StorageSmall'
  chest_lg        = 'Item_StorageLarge'
  bed             = 'Item_BedSimple'
  hammock         = 'Iem_BedHammock'
  receiver        = 'Item_Reciever'
  antenna         = 'Item_Antenna'
  wind_turbine    = 'Item_Turbine'
  bird_nest       = 'Item_BirdNest'
  water_pipe      = 'Item_PipeWater'
  fuel_pipe       = 'Item_Pipe'
  zipline         = 'ItemZiplineBase'
  scarecrow       = 'Item_ScareCrow'
  paint_mill      = 'Item_PaintMill'
  chair           = 'Item_DecoChair01'
  table           = 'Item_DecoSofaTableSquare'
  sofa            = 'Item_DecoSofa'
  cupboard        = 'Item_DecoCupboard03'
  plant_pot       = 'Item_DecoPlantMonstera'
  clock           = 'Item_Clock'
  radio           = 'Item_Radio'
  piano           = 'Item_Piano'
}

function Save-ResizedPng([System.Drawing.Image]$src, [System.Drawing.Rectangle]$srcRect, [string]$dstPath, [int]$size = 128) {
  $bmp = New-Object System.Drawing.Bitmap($size, $size, [System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
  $g = [System.Drawing.Graphics]::FromImage($bmp)
  $g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
  $g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::HighQuality
  $g.PixelOffsetMode = [System.Drawing.Drawing2D.PixelOffsetMode]::HighQuality
  $g.Clear([System.Drawing.Color]::Transparent)
  $dstRect = New-Object System.Drawing.Rectangle(0, 0, $size, $size)
  $g.DrawImage($src, $dstRect, $srcRect, [System.Drawing.GraphicsUnit]::Pixel)
  $g.Dispose()
  $bmp.Save($dstPath, [System.Drawing.Imaging.ImageFormat]::Png)
  $bmp.Dispose()
}

$ok = 0; $pathIds = @{}
foreach ($kv in $buildingIcons.GetEnumerator()) {
  $srcPath = Join-Path $texDir ($kv.Value + '.png')
  if (-not (Test-Path $srcPath)) { throw "Missing building icon: $srcPath" }
  $img = [System.Drawing.Image]::FromFile($srcPath)
  $rect = New-Object System.Drawing.Rectangle(0, 0, $img.Width, $img.Height)
  Save-ResizedPng $img $rect (Join-Path $outDir ($kv.Key + '.png')) 128
  $img.Dispose()
  $ok++
}

$atlasPath = Join-Path $texDir 'ItemIcons.png'
$atlas = [System.Drawing.Image]::FromFile($atlasPath)
try {
  foreach ($kv in $spriteIcons.GetEnumerator()) {
    $jPath = Join-Path $sprDir ($kv.Value + '.json')
    if (-not (Test-Path $jPath)) { throw "Missing sprite json: $jPath" }
    $j = Get-Content $jPath -Raw -Encoding UTF8 | ConvertFrom-Json
    $pidKey = "$($j.m_RD.m_Texture.m_Collection):$($j.m_RD.m_Texture.m_PathID)"
    $pathIds[$pidKey] = ($pathIds[$pidKey] + 1)
    $rx = [int][math]::Round($j.m_Rect.m_X)
    $ry = [int][math]::Round($atlas.Height - $j.m_Rect.m_Y - $j.m_Rect.m_Height)
    $rw = [int][math]::Round($j.m_Rect.m_Width)
    $rh = [int][math]::Round($j.m_Rect.m_Height)
    $rect = New-Object System.Drawing.Rectangle($rx, $ry, $rw, $rh)
    Save-ResizedPng $atlas $rect (Join-Path $outDir ($kv.Key + '.png')) 128
    $ok++
  }
} finally {
  $atlas.Dispose()
}

# Build a verification contact sheet in scratch dir
$scratch = 'C:\Users\dongh\.gemini\antigravity\brain\d4d463c1-025b-49de-b985-8e4bb96a9b5d\scratch'
New-Item -ItemType Directory -Force $scratch | Out-Null
$allIds = @($buildingIcons.Keys) + @($spriteIcons.Keys)
$cols = 10; $rows = [int][math]::Ceiling($allIds.Count / $cols); $cell = 76
$sheet = New-Object System.Drawing.Bitmap(($cols * $cell), ($rows * $cell))
$sg = [System.Drawing.Graphics]::FromImage($sheet)
$sg.Clear([System.Drawing.Color]::FromArgb(14, 29, 44))
$font = New-Object System.Drawing.Font('Consolas', 7)
$brush = [System.Drawing.Brushes]::White
for ($i = 0; $i -lt $allIds.Count; $i++) {
  $id = $allIds[$i]
  $cx = ($i % $cols) * $cell; $cy = [int][math]::Floor($i / $cols) * $cell
  $im = [System.Drawing.Image]::FromFile((Join-Path $outDir "$id.png"))
  $sg.DrawImage($im, $cx + 10, $cy + 4, 56, 56)
  $im.Dispose()
  $sg.DrawString($id, $font, $brush, $cx + 2, $cy + 62)
}
$sg.Dispose(); $font.Dispose()
$sheet.Save((Join-Path $scratch 'icons_contact_sheet.png'), [System.Drawing.Imaging.ImageFormat]::Png)
$sheet.Dispose()

$totalKB = [math]::Round(((Get-ChildItem $outDir -Filter *.png | Measure Length -Sum).Sum / 1KB), 1)
Write-Host "Extracted $ok icons (${totalKB} KB total). Texture PathIDs:"
$pathIds.GetEnumerator() | ForEach-Object { Write-Host "  $($_.Key) -> $($_.Value) sprites" }
