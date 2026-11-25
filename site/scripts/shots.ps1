# Screenshots of every main page at 375 / 768 / 1440 in both themes (headless Edge, against the dev server).
# Usage: powershell -File scripts/shots.ps1 [-Base http://localhost:5173]   Output: site/exports/shots/ (git-ignored)
param([string]$Base = "http://localhost:5173", [string[]]$Only = @())
$E = "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
$out = Join-Path $PSScriptRoot "..\exports\shots"; New-Item -ItemType Directory -Force $out | Out-Null
$prof = Join-Path $env:TEMP "shots-edge"
$wrap = Join-Path $PSScriptRoot "..\public\_frame.html"
# Edge's headless window can't go below ~500px, so narrow widths render inside an iframe of that exact width.
Set-Content -Encoding utf8 $wrap "<html><body style='margin:0'><iframe id=f style='border:0;display:block'></iframe><script>const q=new URLSearchParams(location.search);f.style.width=q.get('w')+'px';f.style.height=q.get('h')+'px';f.src=q.get('u')</script></body></html>"
$pages = @{ upbbl = "/matches/upcoming?for=bbl"; about = "/about"; contact = "/contact"; player = "/players/ba607b88"; players = "/players"; search = "/search?q=india"; match = "/matches/1535465"; matchtest = "/matches/1525661"; results = "/matches/results"; ipl = "/competitions/ipl"; indiamen = "/competitions/india-men"; storylines = "/analysis/storylines"; wpl = "/competitions/wpl"; bbl = "/competitions/bbl"; competitions = "/competitions"; captains = "/analysis/captains-call"; turning = "/analysis/turning-points"; swingers = "/analysis/swingers"; home = "/"; upcoming = "/matches/upcoming"; pack = "/matches/upcoming/2027-01-21-india-v-australia-1st-test"; live = "/matches/live"; graphics = "/graphics?series=bgt"; prematch = "/matches/pre-match" }
$heights = @{ upbbl = 1800; about = 2000; contact = 1100; player = 4200; players = 1800; search = 2600; match = 3600; matchtest = 2200; results = 2600; ipl = 6000; indiamen = 6000; competitions = 1400; storylines = 12000; wpl = 6500; bbl = 6500; captains = 4200; turning = 3600; swingers = 4200; home = 3000; upcoming = 4200; pack = 7500; live = 2200; graphics = 9500; prematch = 3400 }
foreach ($name in $pages.Keys) {
  if ($Only.Count -and -not ($Only -contains $name)) { continue }
  foreach ($th in "light", "dark") {
    foreach ($w in 375, 768, 1440) {
      $h = $heights[$name]; if ($w -lt 1000) { $h = [int]($h * 1.6) }
      $sep = if ($pages[$name].Contains("?")) { "&" } else { "?" }; $u = "$($pages[$name])$($sep)static&theme=$th"
      if ($w -lt 600) { $url = "$Base/_frame.html?w=$w&h=$h&u=" + [uri]::EscapeDataString($u); $win = "600,$h" } else { $url = "$Base$u"; $win = "$w,$h" }
      & $E --headless=new --disable-gpu --hide-scrollbars "--user-data-dir=$prof" --virtual-time-budget=6000 "--window-size=$win" "--screenshot=$out\$name-$w-$th.png" $url 2>$null | Out-Null
    }
  }
}
Remove-Item $wrap -Confirm:$false
Get-ChildItem $out | Measure-Object | Select-Object -ExpandProperty Count
