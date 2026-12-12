# plugin-pack-25 installer for Windows (PowerShell 5.1 or 7). macOS / Linux: install.sh.
# Installs the 24 Claude Code plugins in pack.json at user scope, turns each on or off as
# pack.json says, and installs Agent Reach (default channels only, no logins).
#   .\install.ps1              install / repair everything
#   .\install.ps1 -Core        only the plugins marked "on"
#   .\install.ps1 -Check       change nothing, report; exit 1 if anything is missing or in the wrong state
#   .\install.ps1 -NoAgentReach
#   .\install.ps1 -InstallUv   also install uv (Astral's official installer) if Agent Reach needs it
# If scripts are blocked: powershell -ExecutionPolicy Bypass -File .\install.ps1
param([switch]$Check, [switch]$Core, [switch]$NoAgentReach, [switch]$InstallUv)
$ErrorActionPreference = 'Continue'
$pack = Get-Content -Raw -Encoding UTF8 (Join-Path $PSScriptRoot 'pack.json') | ConvertFrom-Json
$fail = 0

function Has($cmd) { [bool](Get-Command $cmd -ErrorAction SilentlyContinue) }
if (-not (Has 'claude')) { Write-Host 'MISSING: claude. Install Claude Code first: irm https://claude.ai/install.ps1 | iex'; exit 1 }
if (-not (Has 'node'))   { Write-Host 'MISSING: node (Ponytail hooks run on Node). Install Node.js LTS, then rerun.'; exit 1 }
if (-not (Has 'git'))    { Write-Host 'MISSING: git (marketplaces are git clones). Install Git for Windows, then rerun.'; exit 1 }
if (-not ((Has 'python') -or (Has 'py'))) { Write-Host 'note: Python missing; hookify and security-guidance need it when turned on' }

function Json($argsList) {
  $out = & claude @argsList 2>$null
  if ($LASTEXITCODE -ne 0 -or -not $out) { return }
  # PowerShell 5.1 hands a JSON array over as one object; returning the variable unrolls it in both 5.1 and 7.
  $parsed = ($out -join "`n") | ConvertFrom-Json
  return $parsed
}
function AddUvBin {
  $bins = @((Join-Path $HOME '.local\bin'))
  if (Has 'uv') { $b = (& uv tool dir --bin 2>$null) | Select-Object -First 1; if ($b) { $bins += $b.Trim() } }
  foreach ($b in $bins) { if ((Test-Path $b) -and (($env:Path -split ';') -notcontains $b)) { $env:Path = $b + ';' + $env:Path } }
}
function PluginState($id) {
  $row = Json @('plugin', 'list', '--json') | Where-Object { $_.id -eq $id -and $_.scope -eq 'user' } | Select-Object -First 1
  if (-not $row) { return 'missing' }
  if ($row.enabled) { return 'on' } else { return 'off' }
}

# Run from a neutral folder so nothing lands in a project's .claude\settings.json.
Push-Location $env:TEMP
try {
  Write-Host '== marketplaces'
  $known = @(Json @('plugin', 'marketplace', 'list', '--json') | ForEach-Object { $_.name })
  foreach ($m in $pack.marketplaces) {
    if ($known -contains $m.name) { Write-Host ("ok      " + $m.name) }
    elseif ($Check) { Write-Host ("MISSING " + $m.name + " (" + $m.source + ")"); $fail = 1 }
    else {
      & claude plugin marketplace add $m.source *> $null
      if ($LASTEXITCODE -eq 0) { Write-Host ("added   " + $m.name) } else { Write-Host ("FAILED  marketplace add " + $m.source); $fail = 1 }
    }
  }

  Write-Host '== plugins (user scope)'
  foreach ($p in $pack.plugins) {
    if ($Core -and $p.state -eq 'off') { continue }
    $now = PluginState $p.id
    if ($Check) {
      if ($now -eq $p.state) { Write-Host ("ok      {0,-48} {1}" -f $p.id, $now) }
      else { Write-Host ("WRONG   {0,-48} {1} (want {2})" -f $p.id, $now, $p.state); $fail = 1 }
      continue
    }
    if ($now -eq 'missing') {
      & claude plugin install $p.id --scope user *> $null
      if ($LASTEXITCODE -ne 0) { Write-Host ("FAILED  install " + $p.id); $fail = 1; continue }
      $now = 'on'
    }
    if ($p.state -eq 'on'  -and $now -ne 'on')  { & claude plugin enable  $p.id --scope user *> $null; if ($LASTEXITCODE -ne 0) { $fail = 1 } }
    if ($p.state -eq 'off' -and $now -ne 'off') { & claude plugin disable $p.id --scope user *> $null; if ($LASTEXITCODE -ne 0) { $fail = 1 } }
    Write-Host ("ok      {0,-48} {1}" -f $p.id, (PluginState $p.id))
  }

  # The plugin and a copied ponytail skill folder would load the same rules twice.
  $dup = Join-Path $HOME '.claude\skills\ponytail'
  if ((Test-Path $dup) -and ((PluginState 'ponytail@ponytail') -eq 'on')) {
    if ($Check) { Write-Host 'WARN    ~\.claude\skills\ponytail duplicates the plugin' }
    else {
      $off = Join-Path $HOME '.claude\skills-off'
      New-Item -ItemType Directory -Force $off | Out-Null
      Move-Item -Force $dup (Join-Path $off 'ponytail')
      Write-Host 'moved   ~\.claude\skills\ponytail -> ~\.claude\skills-off\ (plugin replaces it)'
    }
  }

  if (-not $NoAgentReach) {
    Write-Host '== agent-reach'
    AddUvBin
    if (Has 'agent-reach') {
      $v = (& agent-reach version 2>$null) -join ''
      try { $v = ($v | ConvertFrom-Json).result.version } catch {}
      Write-Host ("ok      agent-reach " + $v)
    }
    elseif ($Check) { Write-Host 'MISSING agent-reach'; $fail = 1 }
    else {
      if (-not (Has 'uv') -and $InstallUv) {
        powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
        AddUvBin
      }
      if (-not (Has 'uv')) { Write-Host 'SKIPPED agent-reach: needs uv. Rerun with -InstallUv, or install uv yourself.'; $fail = 1 }
      else {
        & uv tool install $pack.cli[0].source *> $null
        $ok = ($LASTEXITCODE -eq 0)
        & uv tool update-shell *> $null   # keeps uv's bin folder on PATH for new terminals
        AddUvBin
        if ($ok -and (Has 'agent-reach')) {
          & agent-reach setup *> $null
          if ($LASTEXITCODE -eq 0) { Write-Host 'added   agent-reach (default channels: web, github, youtube, bilibili, v2ex)' }
          else { Write-Host 'FAILED  agent-reach setup; run: agent-reach doctor'; $fail = 1 }
        } else { Write-Host 'FAILED  agent-reach install; if not found, run: uv tool update-shell, open a new terminal, rerun'; $fail = 1 }
      }
    }
  }
} finally { Pop-Location }

if (-not $Check) { Write-Host 'Restart Claude Code (quit fully, reopen) so plugins and hooks load.' }
exit $fail
