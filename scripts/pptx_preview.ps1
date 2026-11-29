# pptx_preview.ps1 — let Microsoft PowerPoint itself render a .pptx (Windows only).
#
# Exports every slide as PNG and, by default, an MP4 in which each Morph transition is played,
# so you can check the frames *between* slides — python-pptx can only check the XML.
#
#   pwsh -File scripts/pptx_preview.ps1 -Pptx .\deck.pptx -OutDir .\preview
#   ffmpeg -i .\preview\deck.mp4 -vf "fps=6,scale=384:-1,tile=8x6" -frames:v 1 .\preview\contact.png
#
# Needs a desktop PowerPoint (2019 / 365). Run it from PowerShell 7 (pwsh); Windows PowerShell 5.1
# can fail on Quit() with TYPE_E_CANTLOADLIBRARY.
param(
  [Parameter(Mandatory = $true)][string]$Pptx,
  [Parameter(Mandatory = $true)][string]$OutDir,
  [switch]$NoVideo,
  [double]$SlideSeconds = 1.0,
  [int]$Height = 720
)
$ErrorActionPreference = "Stop"
$Pptx = (Resolve-Path $Pptx).Path
New-Item -ItemType Directory -Force $OutDir | Out-Null
$OutDir = (Resolve-Path $OutDir).Path
$app = New-Object -ComObject PowerPoint.Application
try {
  "PowerPoint $($app.Version)"
  $pres = $app.Presentations.Open($Pptx, -1, 0, 0)   # read-only, no window
  $i = 0
  foreach ($s in $pres.Slides) {
    $i++
    $s.Export((Join-Path $OutDir ("slide{0:D2}.png" -f $i)), "PNG", 1920, 1080)
    $tr = $s.SlideShowTransition
    "slide {0:D2}: transition effect {1}, {2}s" -f $i, $tr.EntryEffect, $tr.Duration   # 3954 = Morph
  }
  if (-not $NoVideo) {
    $mp4 = Join-Path $OutDir "deck.mp4"
    if (Test-Path $mp4) { Remove-Item $mp4 }
    $pres.CreateVideo($mp4, $false, $SlideSeconds, $Height, 30, 85)
    $t0 = Get-Date
    while ($true) {
      $st = $pres.CreateVideoStatus   # 1 in progress, 2 queued, 3 done, 4 failed
      if ($st -eq 3) { "video: $mp4"; break }
      if ($st -eq 4) { throw "CreateVideo failed" }
      if (((Get-Date) - $t0).TotalSeconds -gt 600) { throw "CreateVideo timed out" }
      Start-Sleep -Milliseconds 500
    }
  }
  $pres.Close()
} finally {
  $app.Quit()
  [System.Runtime.Interopservices.Marshal]::ReleaseComObject($app) | Out-Null
}
