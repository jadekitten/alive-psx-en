<# Patches the three Japanese discs of Alive (.chd or .bin) to English. The originals are only read.
   .\apply.ps1 -Source "D:\games\Alive" [-Out ".\English"]
   Needs xdelta3.exe (and chdman.exe for .chd files) next to this script or on PATH. #>
param([Parameter(Mandatory)][string]$Source, [string]$Out = (Join-Path $PSScriptRoot 'English'))
$ErrorActionPreference = 'Stop'
$jp = @{1='83209700f430f49cbaa2c1918aa33e4ff826b8cca0e7a5325c5362a7b4806297'; 2='6d781d27fb29eabdb4b6a709eb07081445158d37cdab909178c3cafa713e3ac4'; 3='d04a9c906003875af78047f7877b5473fe77275174ef5257623b04819af95803'}
$en = @{1='ff81e4d17e951fd211c033190a08099bdc770606f0713db00b3388c49132e12b'; 2='715975856b1fc67afaf49fc224043afcb7c97cd1b5246a2dc147ae34da308607'; 3='eefeaacdc54d8b340c5a9d177cb0aa15a17571c56046b2d28099f0bbf6750b6c'}
function Find-Tool($names) {
  foreach ($n in $names) { $p = Join-Path $PSScriptRoot $n; if (Test-Path -LiteralPath $p) { return $p }; $c = Get-Command $n -ErrorAction SilentlyContinue; if ($c) { return $c.Source } }
  throw "$($names[0]) was not found. Put it next to apply.ps1."
}
$patches = if (Test-Path (Join-Path $PSScriptRoot 'patch')) { Join-Path $PSScriptRoot 'patch' } else { $PSScriptRoot }
$xdelta = Find-Tool @('xdelta3.exe', 'xdelta.exe')
New-Item -ItemType Directory -Force $Out | Out-Null
foreach ($d in 1..3) {
  $name = "Alive (English) (Disc $d)"; $temp = $null
  $f = Get-ChildItem -LiteralPath $Source -File | Where-Object { $_.Name -like "*Disc $d*" -and $_.Name -notlike '*English*' -and $_.Extension -in '.bin', '.chd' } | Sort-Object Extension | Select-Object -First 1
  if (-not $f) { throw "No .bin or .chd with 'Disc $d' in its name in $Source" }
  $bin = $f.FullName
  try {
    if ($f.Extension -eq '.chd') {
      $temp = Join-Path $Out "temp_disc$d"; $bin = "$temp.bin"
      & (Find-Tool @('chdman.exe')) extractcd -f -i $f.FullName -o "$temp.cue" -ob $bin | Out-Null
      if ($LASTEXITCODE) { throw "chdman could not read $($f.Name)" }
    }
    if ((Get-FileHash -LiteralPath $bin -Algorithm SHA256).Hash -ne $jp[$d]) { throw "$($f.Name) is not the expected Japanese disc $d" }
    & $xdelta -d -f -s $bin (Join-Path $patches "$name.xdelta") (Join-Path $Out "$name.bin")
    if ($LASTEXITCODE) { throw "The patch for disc $d failed" }
  } finally { if ($temp) { Remove-Item -LiteralPath "$temp.bin", "$temp.cue" -ErrorAction SilentlyContinue } }
  if ((Get-FileHash -LiteralPath (Join-Path $Out "$name.bin") -Algorithm SHA256).Hash -ne $en[$d]) { throw "Disc $d came out wrong" }
  Copy-Item -LiteralPath (Join-Path $patches "$name.cue") $Out; Write-Host "Disc $d OK"
}
Copy-Item -LiteralPath (Join-Path $patches 'Alive (English).m3u') $Out
Write-Host "Done. Open 'Alive (English).m3u' in $Out"
