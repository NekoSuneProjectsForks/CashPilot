<#
.SYNOPSIS
  Install the CashPilot host agent on this Windows computer.

.DESCRIPTION
  Copies cashpilot-agent.exe to %LOCALAPPDATA%\CashPilot, saves the UI address
  and fleet key, sends a first heartbeat, and registers a scheduled task that
  starts the agent hidden at every logon of the current user. It runs as that
  user, not as SYSTEM, because the browser extensions it looks for live in the
  user's own browser profiles.

.EXAMPLE
  .\install-agent.ps1 -UiUrl http://192.168.1.10:8080 -ApiKey <CASHPILOT_API_KEY>

.EXAMPLE
  .\install-agent.ps1 -Uninstall
#>
[CmdletBinding()]
param(
  [string]$UiUrl,
  [string]$ApiKey,
  [string]$Name = $env:COMPUTERNAME,
  [string]$Exe = (Join-Path $PSScriptRoot 'cashpilot-agent.exe'),
  [switch]$Uninstall
)

$ErrorActionPreference = 'Stop'
$TaskName = 'CashPilot host agent'
$InstallDir = Join-Path $env:LOCALAPPDATA 'CashPilot'
$Target = Join-Path $InstallDir 'cashpilot-agent.exe'

if ($Uninstall) {
  Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false -ErrorAction SilentlyContinue
  Get-Process cashpilot-agent -ErrorAction SilentlyContinue | Stop-Process -Force
  Remove-Item $Target -ErrorAction SilentlyContinue
  Write-Host "Removed. Its state in $env:APPDATA\CashPilot\agent was kept; delete that folder to forget this computer's key."
  return
}

if (-not $UiUrl -or -not $ApiKey) { throw 'Give -UiUrl and -ApiKey (the fleet CASHPILOT_API_KEY).' }
if (-not (Test-Path $Exe)) { throw "cashpilot-agent.exe not found at $Exe" }

New-Item -ItemType Directory -Force -Path $InstallDir | Out-Null
Get-Process cashpilot-agent -ErrorAction SilentlyContinue | Stop-Process -Force
Copy-Item $Exe $Target -Force

& $Target --ui-url $UiUrl --api-key $ApiKey --name $Name --save --once
if ($LASTEXITCODE -ne 0) { throw "The first heartbeat failed; see $env:APPDATA\CashPilot\agent\agent.log" }

$action = New-ScheduledTaskAction -Execute 'conhost.exe' -Argument "--headless `"$Target`""
$trigger = New-ScheduledTaskTrigger -AtLogOn -User "$env:USERDOMAIN\$env:USERNAME"
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries `
  -ExecutionTimeLimit ([TimeSpan]::Zero) -RestartCount 3 -RestartInterval (New-TimeSpan -Minutes 1)
Register-ScheduledTask -TaskName $TaskName -Action $action -Trigger $trigger -Settings $settings `
  -Description 'Reports the earning apps and browser extensions on this computer to CashPilot.' -Force | Out-Null
Start-ScheduledTask -TaskName $TaskName

Write-Host "Installed. '$Name' now appears on the Fleet page of $UiUrl."
