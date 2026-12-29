# Full local regression test runner for Raft Architect
# Usage: powershell -ExecutionPolicy Bypass -File tools\run_tests.ps1 [-Port 18080]
param([int]$Port = 18080)
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
$failures = @()
function Check([string]$label, [bool]$cond, [string]$detail = '') {
  if ($cond) { Write-Host "[PASS] $label" -ForegroundColor Green }
  else { Write-Host "[FAIL] $label $detail" -ForegroundColor Red; $script:failures += "$label $detail" }
}

Write-Host "=== 1. Asset, Manifest, Icon & Config Integrity ===" -ForegroundColor Cyan
$html = Get-Content (Join-Path $root 'index.html') -Raw -Encoding UTF8
$itemIds = ([regex]"\{\s*id:\s*'([a-z0-9_]+)',\s*name:\s*'[^']+',\s*cat:").Matches($html) | ForEach-Object { $_.Groups[1].Value } | Where-Object { $_ -ne 'decor_prop' }
Check "Catalog item IDs parsed ($($itemIds.Count) items)" ($itemIds.Count -eq 78) "found $($itemIds.Count)"

$manifestBytes = [System.IO.File]::ReadAllBytes((Join-Path $root 'models\manifest.json'))
$noBom = -not ($manifestBytes.Length -ge 3 -and $manifestBytes[0] -eq 0xEF -and $manifestBytes[1] -eq 0xBB -and $manifestBytes[2] -eq 0xBF)
Check "models/manifest.json has no UTF-8 BOM" $noBom

$manifest = Get-Content (Join-Path $root 'models\manifest.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$report = Get-Content (Join-Path $root 'tools\model_report.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$undersizedMulti = @()
$whMatches = [regex]::Matches($html, "id:\s*'([a-z0-9_]+)'[^\}]+?w:\s*(\d+),\s*h:\s*(\d+)")
$catWH = @{}
foreach ($wm in $whMatches) {
  $cid = $wm.Groups[1].Value
  if (-not $catWH.ContainsKey($cid)) { $catWH[$cid] = @([int]$wm.Groups[2].Value, [int]$wm.Groups[3].Value) }
}
foreach ($cid in $itemIds) {
  $cw = $catWH[$cid][0]; $ch = $catWH[$cid][1]
  if ($cw -le 1 -and $ch -le 1) { continue }
  $cfg = $manifest.models.$cid; $r = $report.$cid
  if (-not $cfg -or -not $r -or -not $r.bbox) { continue }
  $sx = ($r.bbox.max[0] - $r.bbox.min[0]) * $cfg.scale
  $sz = ($r.bbox.max[2] - $r.bbox.min[2]) * $cfg.scale
  if (($cfg.rotY % 180) -ne 0) { $t = $sx; $sx = $sz; $sz = $t }
  $fx = $sx / $cw; $fz = $sz / $ch
  if ($fx -lt 0.72 -or $fz -lt 0.72) { $undersizedMulti += "$cid($([math]::Round($fx*100))%x$([math]::Round($fz*100))%)" }
}
Check "All multi-tile 3D models fill >=72% of selection footprint" ($undersizedMulti.Count -eq 0) "undersized=[$($undersizedMulti -join ', ')]"
$modelMap = Get-Content (Join-Path $root 'model_map.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$missingGlb = @(); $badGlb = @(); $missingManifest = @(); $missingIcon = @(); $badIcon = @(); $missingMap = @()
foreach ($id in $itemIds) {
  $glb = Join-Path $root "models\$id.glb"
  if (-not (Test-Path $glb)) { $missingGlb += $id }
  else {
    $hdr = [System.IO.File]::ReadAllBytes($glb)
    if ($hdr.Length -lt 1024 -or [Text.Encoding]::ASCII.GetString($hdr, 0, 4) -ne 'glTF' -or $hdr.Length -gt 5MB) { $badGlb += "$id($($hdr.Length))" }
  }
  if (-not $manifest.models.$id) { $missingManifest += $id }
  if (-not $modelMap.items.$id) { $missingMap += $id }
  $ico = Join-Path $root "icons\$id.png"
  if (-not (Test-Path $ico)) { $missingIcon += $id }
  else {
    $ph = [System.IO.File]::ReadAllBytes($ico)
    if ($ph.Length -lt 200 -or $ph[0] -ne 0x89 -or $ph[1] -ne 0x50 -or $ph[2] -ne 0x4E -or $ph[3] -ne 0x47) { $badIcon += $id }
  }
}
Check "All 78 models/*.glb present & valid glTF (<5MB)" ($missingGlb.Count -eq 0 -and $badGlb.Count -eq 0) "missing=[$($missingGlb -join ',')] bad=[$($badGlb -join ',')]"
Check "All 78 models/manifest.json entries present" ($missingManifest.Count -eq 0) "missing=[$($missingManifest -join ',')]"
Check "All 78 model_map.json entries present" ($missingMap.Count -eq 0) "missing=[$($missingMap -join ',')]"
Check "All 78 icons/*.png present & valid PNG" ($missingIcon.Count -eq 0 -and $badIcon.Count -eq 0) "missing=[$($missingIcon -join ',')] bad=[$($badIcon -join ',')]"

$rulesOk = $false
try { $null = Get-Content (Join-Path $root 'database.rules.json') -Raw -Encoding UTF8 | ConvertFrom-Json; $rulesOk = $true } catch {}
Check "database.rules.json is valid JSON" $rulesOk
Check "firebase-config.js exists" (Test-Path (Join-Path $root 'firebase-config.js'))
Check ".nojekyll exists for GitHub Pages" (Test-Path (Join-Path $root '.nojekyll'))

Write-Host "`n=== 2. Headless Browser Regression Suite (?selftest) ===" -ForegroundColor Cyan
$chrome = @("C:\Program Files\Google\Chrome\Application\chrome.exe", "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe") | Where-Object { Test-Path $_ } | Select-Object -First 1
Check "Headless browser binary available" ([bool]$chrome) "Chrome/Edge not found"

if ($chrome) {
  $srv = Start-Process powershell -ArgumentList "-ExecutionPolicy Bypass -File `"$root\serve.ps1`" -Port $Port" -PassThru -WindowStyle Hidden
  try {
    Start-Sleep -Milliseconds 1200
    $dom = & $chrome --headless=new --disable-gpu-sandbox --use-angle=swiftshader --enable-unsafe-swiftshader --virtual-time-budget=9000 --dump-dom "http://localhost:$Port/index.html?selftest" 2>$null | Out-String
    $m = ([regex]'<pre id="selftestResult">(.*?)</pre>').Match($dom)
    Check "Selftest DOM output rendered" $m.Success
    if ($m.Success) {
      $rep = [System.Net.WebUtility]::HtmlDecode($m.Groups[1].Value) | ConvertFrom-Json
      Check "Three.js & GLTFLoader loaded" ([bool]$rep.three)
      Check "WebGL 3D context initialized" ([bool]$rep.webgl)
      Check "All in-app suites passed ($($rep.passed)/$($rep.total))" ($rep.failed -eq 0 -and $rep.total -ge 50)
      foreach ($s in $rep.suites) {
        $failedCases = @($s.cases | Where-Object { -not $_.pass })
        if ($failedCases.Count -gt 0) {
          foreach ($fc in $failedCases) { Write-Host "  -> FAIL [$($s.name)] $($fc.label) $($fc.detail)" -ForegroundColor Red }
        }
      }
    }

    # 3. Live HTTP GLB Manifest Calibration & 3D Bounding-Box Parity Check (?selftest&models via CDP)
    Write-Host "`n=== 3. Live HTTP GLB Calibration & Placement Integrity ===" -ForegroundColor Cyan
    $cdpPort = $Port + 1100
    $profTmp = Join-Path $env:TEMP "raft_test_cdp_$Port"
    New-Item -ItemType Directory -Force -Path $profTmp | Out-Null
    $chProc = Start-Process $chrome -ArgumentList "--headless=new","--remote-debugging-port=$cdpPort","--user-data-dir=`"$profTmp`"","--no-first-run","http://localhost:$Port/index.html?selftest&models" -PassThru -WindowStyle Hidden
    try {
      $wsUrl = $null
      for ($wi = 0; $wi -lt 25; $wi++) {
        try {
          $tabs = Invoke-RestMethod "http://127.0.0.1:$cdpPort/json" -TimeoutSec 2
          $pg = $tabs | Where-Object { $_.type -eq 'page' -and $_.webSocketDebuggerUrl } | Select-Object -First 1
          if ($pg) { $wsUrl = $pg.webSocketDebuggerUrl; break }
        } catch {}
        Start-Sleep -Milliseconds 300
      }
      Check "Live GLB CDP session established" ([bool]$wsUrl)
      if ($wsUrl) {
        $ws = New-Object System.Net.WebSockets.ClientWebSocket
        $ct = [System.Threading.CancellationToken]::None
        $ws.ConnectAsync([Uri]$wsUrl, $ct).GetAwaiter().GetResult() | Out-Null
        $evalCdp = {
          param([int]$id, [string]$expr)
          $payload = (@{ id = $id; method = 'Runtime.evaluate'; params = @{ expression = $expr; returnByValue = $true } } | ConvertTo-Json -Compress -Depth 5)
          $bytes = [Text.Encoding]::UTF8.GetBytes($payload)
          $ws.SendAsync([ArraySegment[byte]]::new($bytes), [System.Net.WebSockets.WebSocketMessageType]::Text, $true, $ct).GetAwaiter().GetResult() | Out-Null
          $buf = New-Object byte[] 65536
          while ($true) {
            $ms = New-Object System.IO.MemoryStream
            do {
              $res = $ws.ReceiveAsync([ArraySegment[byte]]::new($buf), $ct).GetAwaiter().GetResult()
              $ms.Write($buf, 0, $res.Count)
            } while (-not $res.EndOfMessage)
            $txt = [Text.Encoding]::UTF8.GetString($ms.ToArray())
            $obj = $txt | ConvertFrom-Json
            if ($obj.id -eq $id) { return $obj.result.result.value }
          }
        }
        $liveJson = $null
        for ($pi = 1; $pi -le 30; $pi++) {
          $raw = & $evalCdp $pi "document.getElementById('selftestResult') ? document.getElementById('selftestResult').textContent : ''"
          if ($raw) { $liveJson = $raw; break }
          Start-Sleep -Milliseconds 400
        }
        try { $ws.CloseAsync([System.Net.WebSockets.WebSocketCloseStatus]::NormalClosure, 'done', $ct).GetAwaiter().GetResult() | Out-Null } catch {}
        Check "Live GLB selftest completed" ([bool]$liveJson)
        if ($liveJson) {
          $lrep = $liveJson | ConvertFrom-Json
          $lchk = $lrep.liveGlbCheck
          $lfail = @($lchk.failures)
          Check "Live HTTP GLB manifest calibration & 3D bbox parity ($($lchk.checked) models)" ($lchk.checked -ge 20 -and $lfail.Count -eq 0) ($lfail -join '; ')
          Check "Live GLB run all suites passed ($($lrep.passed)/$($lrep.total))" ($lrep.failed -eq 0)
        }
      }
    } finally {
      if ($chProc -and -not $chProc.HasExited) { Stop-Process -Id $chProc.Id -Force -ErrorAction SilentlyContinue }
      Remove-Item $profTmp -Recurse -Force -ErrorAction SilentlyContinue
    }
  } finally {
    if ($srv -and -not $srv.HasExited) { Stop-Process -Id $srv.Id -Force -ErrorAction SilentlyContinue }
  }
}

Write-Host ""
if ($failures.Count -gt 0) {
  Write-Host "FAILED ($($failures.Count) error(s))" -ForegroundColor Red
  exit 1
} else {
  Write-Host "ALL REGRESSION CHECKS PASSED!" -ForegroundColor Green
  exit 0
}
