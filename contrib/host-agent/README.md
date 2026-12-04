# CashPilot host agent

The Docker worker sees containers. Many earners also run as a **desktop app** or a
**browser extension** on an ordinary Windows, macOS or Linux computer. The host
agent finds them there and reports them to your CashPilot UI, where they show up on
the dashboard and the Fleet page like a phone's apps: running, stopped, or unknown.

It only reads. It never installs, starts, stops or changes anything, and it sends
service names only: no paths, profile names, extension settings or browsing data.

## What it looks at

Each catalog entry may carry a `detect:` block (`services/_schema.yml`):

| Source | Windows | macOS | Linux |
|---|---|---|---|
| Running processes | `tasklist` | `ps` | `/proc` |
| Installed programs | Uninstall registry keys | `/Applications` | `.desktop` files |
| Known install paths | yes | yes | yes |
| Chromium extensions (Chrome, Edge, Brave, Opera, Vivaldi, Chromium) | every profile | every profile | every profile |
| Firefox add-ons | every profile | every profile | every profile |

An extension counts as running while a browser that has it enabled is open.

## Windows

1. Download `cashpilot-agent-windows-x64.zip` from the release (or the
   *Host agent* workflow's artifacts) and unzip it.
2. In PowerShell, in that folder:

   ```powershell
   Set-ExecutionPolicy -Scope Process Bypass
   .\install-agent.ps1 -UiUrl http://<ui-address>:8080 -ApiKey <CASHPILOT_API_KEY>
   ```

   It copies the agent to `%LOCALAPPDATA%\CashPilot`, enrols the computer, and adds
   a scheduled task that starts it hidden at logon. `-Uninstall` removes it.

To see what it finds without reporting anything: `cashpilot-agent.exe --scan`.

## macOS and Linux

```bash
./cashpilot-agent --ui-url http://<ui-address>:8080 --api-key <CASHPILOT_API_KEY> --save
```

Keep it running with a LaunchAgent or a systemd user unit. From a checkout,
`python -m app.host_agent ...` does the same.

## On a Docker worker

A worker that runs directly on a computer (not in a container) can report the same
list beside its containers: set `CASHPILOT_HOST_DETECT=on`. Inside a container the
scan would only see the container, so it is off by default.
