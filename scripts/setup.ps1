<#
.SYNOPSIS
  Link sis + core (CONTENTY) skills and plugins on Windows 11 for Antigravity, Claude Code, and OpenCode.
.DESCRIPTION
  Idempotent setup script. Uses core/ submodule if initialized, else sibling ..\CONTENTY fallback.
#>
param(
  [ValidateSet("antigravity", "claude", "opencode", "all")]
  [string]$Target = "all"
)

$ErrorActionPreference = "Stop"
$Root = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$Core = Join-Path $Root "core"
if (-not (Test-Path (Join-Path $Core "skills"))) {
  $SiblingCore = Join-Path (Split-Path $Root -Parent) "CONTENTY"
  if (Test-Path (Join-Path $SiblingCore "skills")) {
    $Core = $SiblingCore
    Write-Host "Bilgi: core/ bos oldugu icin kardes motor kullaniliyor -> $Core"
  } else {
    Write-Error "CONTENTY motoru bulunamadi. Once calistir: git submodule update --init --recursive"
    exit 1
  }
}

function Ensure-JunctionOrCopy {
  param([string]$Source, [string]$Dest)
  if (Test-Path $Dest) {
    $item = Get-Item $Dest -Force
    if ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) {
      cmd /c rmdir "$Dest" | Out-Null
    } else {
      Remove-Item -Path $Dest -Recurse -Force
    }
  }
  try {
    New-Item -ItemType Junction -Path $Dest -Target $Source | Out-Null
  } catch {
    Copy-Item -Path $Source -Destination $Dest -Recurse -Force
  }
}

function Link-Antigravity {
  $dest = Join-Path $HOME ".gemini\config\plugins\contenty-studio"
  New-Item -ItemType Directory -Path $dest -Force | Out-Null
  Copy-Item (Join-Path $Core "plugins\contenty-studio\plugin.json") $dest -Force
  Copy-Item (Join-Path $Core "plugins\contenty-studio\README.md") $dest -Force
  Copy-Item (Join-Path $Core "plugins\contenty-studio\mcp_config.template.json") $dest -Force
  Ensure-JunctionOrCopy -Source (Join-Path $Core "plugins\contenty-studio\profiles") -Dest (Join-Path $dest "profiles")
  Ensure-JunctionOrCopy -Source (Join-Path $Core "plugins\contenty-studio\rules") -Dest (Join-Path $dest "rules")
  Ensure-JunctionOrCopy -Source (Join-Path $Core "skills") -Dest (Join-Path $dest "skills")
  Write-Host "[Antigravity] Eklenti ve core skill'ler baglandi -> $dest"
}

function Link-Claude {
  $dest = Join-Path $HOME ".claude\skills"
  New-Item -ItemType Directory -Path $dest -Force | Out-Null
  Get-ChildItem (Join-Path $Core "skills") -Directory | ForEach-Object {
    Ensure-JunctionOrCopy -Source $_.FullName -Dest (Join-Path $dest $_.Name)
  }
  Write-Host "[Claude Code] Core skill'ler baglandi -> $dest"
}

function Link-OpenCode {
  Write-Host "[OpenCode] Kok AGENTS.md -> CLAUDE.md dogrudan okunur (ek baglanti gerekmez)."
}

switch ($Target) {
  "antigravity" { Link-Antigravity }
  "claude"      { Link-Claude }
  "opencode"    { Link-OpenCode }
  "all" {
    Link-Antigravity
    Link-Claude
    Link-OpenCode
  }
}

if ((Test-Path (Join-Path $Core "package.json")) -and -not (Test-Path (Join-Path $Core "node_modules\playwright")) -and (Get-Command "npm" -ErrorAction SilentlyContinue)) {
  Write-Host "Node bagimliliklari yukleniyor (npm --prefix core install)..."
  npm --prefix $Core install --no-audit --no-fund
}

$DoctorScript = Join-Path $Core "scripts\doctor.py"
if (Test-Path $DoctorScript) {
  Write-Host "Ortam saglik kontrolu calistiriliyor (doctor.py)..."
  python $DoctorScript
  if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}
