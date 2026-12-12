# Motion Studio: install the 9 tools for Claude Code / Claude Desktop on Windows.
# Run in PowerShell (not as admin):  powershell -ExecutionPolicy Bypass -File install-windows.ps1
# If you installed the motion-studio plugin, its pixelfx and lemo-opuscar skills are already there; the
# upstream plugins below are the same skills from their own marketplaces (keep one of the two).
# Safe to run again: each step checks first. Steps that fail are reported at the end, the rest still run.
$ErrorActionPreference = "Continue"
$failed = @()
function Have($cmd) { [bool](Get-Command $cmd -ErrorAction SilentlyContinue) }
function Step($name, [scriptblock]$body) {
  Write-Host "`n== $name" -ForegroundColor Cyan
  $global:LASTEXITCODE = 0
  try { & $body; if ($LASTEXITCODE -and $LASTEXITCODE -ne 0) { throw "exit $LASTEXITCODE" } }
  catch { Write-Host "!! $name failed: $_" -ForegroundColor Yellow; $script:failed += $name }
}
function Winget($id) {
  if (-not (winget list --id $id -e 2>$null | Select-String $id)) {
    winget install --id $id -e --accept-source-agreements --accept-package-agreements
  } else { Write-Host "$id already installed" }
}

Step "Base tools (git, Node, Python, ffmpeg)" {
  if (-not (Have git))    { Winget "Git.Git" }
  if (-not (Have node))   { Winget "OpenJS.NodeJS.LTS" }
  if (-not (Have py))     { Winget "Python.Python.3.12" }
  if (-not (Have ffmpeg)) { Winget "Gyan.FFmpeg" }
}
# winget installs land on PATH only in new terminals: refresh this session's PATH
$env:Path = [Environment]::GetEnvironmentVariable("Path", "Machine") + ";" + [Environment]::GetEnvironmentVariable("Path", "User")

Step "Video ShotCraft skill" { npx -y skills add Vincentwei1021/video-shotcraft }

if (Have claude) {
  Step "pixelfx plugin" {
    claude plugin marketplace add patch-gg/pixelfx
    claude plugin install pixelfx@pixelfx
  }
  Step "Lemo-Opuscar plugin" {
    claude plugin marketplace add lemomo-ai/lemo-opuscar
    claude plugin install lemo-opuscar@lemolab
  }
  Step "Blender Skills plugin (94 skills, run through Blender MCP)" {
    claude plugin marketplace add arjun988/blender-skills
    claude plugin install blender-skills@blender-skills
  }
} else {
  Write-Host "`n!! Claude Code CLI not found: install it, then run this script again for pixelfx and Lemo-Opuscar." -ForegroundColor Yellow
  $failed += "Claude Code CLI missing (pixelfx, Lemo-Opuscar)"
}

Step "Python packages (librosa, Manim, Playwright, ffmpeg 7)" {
  py -m pip install --upgrade librosa soundfile manim playwright imageio-ffmpeg
  py -m playwright install chromium
}

Step "earshot (sound effects in code; base install, no 2 GB listening models)" {
  py -m pip install --upgrade "earshot[mcp] @ git+https://github.com/Leonxlnx/earshot"
  py -m earshot make "a soft success sound" -o "$env:TEMP\earshot_test.wav"   # first call compiles once
}
if (Have claude) {
  Step "earshot plugin (skills, MCP server, /earshot:make)" {
    claude plugin marketplace add Leonxlnx/earshot
    claude plugin install earshot@earshot
  }
}

Step "Blender + Blender MCP" {
  Winget "BlenderFoundation.Blender"
  if (-not (Have uvx)) { Winget "astral-sh.uv" }
  $env:Path = [Environment]::GetEnvironmentVariable("Path", "Machine") + ";" + [Environment]::GetEnvironmentVariable("Path", "User")
  uvx mcp-for-blender setup     # asks which Claude apps to connect, installs and enables the addon
}

Step "Motion Studio skill into Claude Code" {
  $src = Split-Path -Parent $PSScriptRoot
  $dst = Join-Path $env:USERPROFILE ".claude\skills\motion-studio"
  New-Item -ItemType Directory -Force -Path $dst | Out-Null
  Copy-Item -Recurse -Force (Join-Path $src "*") $dst -Exclude "node_modules", "dist"
  Write-Host "copied to $dst"
}

Write-Host "`n== Check" -ForegroundColor Cyan
if (Have claude) { claude plugin list; claude mcp list }
py -c "import librosa, manim; print('librosa', librosa.__version__, '| manim', manim.__version__)"
py -m earshot doctor
if ($failed.Count) { Write-Host "`nNeeds attention: $($failed -join ', ')" -ForegroundColor Yellow }
else { Write-Host "`nAll done. Quit Claude from the system tray, reopen it, then open Blender." -ForegroundColor Green }
