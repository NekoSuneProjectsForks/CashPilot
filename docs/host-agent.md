# Desktop apps and browser extensions (host agent)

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

## Docker on Windows

The Docker side needs nothing Windows-specific: install Docker Desktop (WSL 2
backend), then run the same `docker-compose.yml` as on Linux. Docker Desktop
provides `/var/run/docker.sock` inside its Linux VM, which is what the socket
proxy mounts. The containers are Linux containers, so a Windows PC runs the
Docker earners through the worker and the Windows-only earners (GAIMIN,
NiceHash QuickMiner, desktop apps) natively, reported by this agent.

## How the dashboard shows them

- The computer appears on the **Fleet** page with the OS as its flag, and its
  apps listed like a phone's.
- Each detected service appears on the dashboard as an external copy on that
  computer: no Start, Stop or Logs buttons, because CashPilot did not start it.
- A stopped app or an extension whose browser is closed shows as **Not running**,
  and "unknown" when the computer could not read its process list.

## Adding detection to a service

Add a `detect:` block to the service's YAML (see `services/_schema.yml`):

```yaml
detect:
  windows:
    processes: ["Honeygain"]      # process names, case-insensitive, without .exe
    installed: ["^Honeygain"]     # regexes against installed program names
    paths: ['%LOCALAPPDATA%\Programs\Honeygain']
  macos:
    processes: ["Honeygain"]
  extensions:
    chromium: ["ilehaonighjijnmpnagapkhpcdbhclfg"]  # Chrome Web Store id
    firefox: ["addon@example.com"]                   # add-on id
  android:
    packages: ["com.example.app"]  # for the Android client
```

## Builds on the NekoSuneProjectsForks fork

Pull requests run validation. A matching change merged to main builds the Linux
Docker images or the Windows x64 host agent. The **Fork images** and **Host agent**
workflows can also be run from Actions for a branch. Branches under `build/`
can trigger preview builds when the corresponding inputs change. Only the
main Docker build updates the `latest` tags.

Download `cashpilot-agent-windows-x64` from the Host agent run artifacts to
track Windows desktop earners. For full Docker management on Windows, run the
Linux worker image through Docker Desktop with the WSL 2 backend.
