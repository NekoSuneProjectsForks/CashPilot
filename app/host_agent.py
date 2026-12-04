"""CashPilot host agent: report a computer's earning apps and browser extensions.

The Docker worker manages containers. Many earners also run as a desktop app
(Honeygain, EarnApp, Grass, Hivello, GAIMIN...) or a browser extension (Grass,
Gradient, Bless, Nodepay...), and those live outside Docker on an ordinary
Windows, macOS or Linux computer. This agent runs on that computer, finds them
with app/host_detect.py from the catalog's ``detect:`` blocks, and reports them
to the CashPilot UI as a worker of ``device_type: host``, the way the Android
client reports a phone's apps. It never starts, stops or changes anything.

Run it:

    cashpilot-agent.exe --ui-url http://192.168.1.10:8080 --api-key <CASHPILOT_API_KEY>
    python -m app.host_agent --ui-url ... --api-key ...      # from a checkout
    python -m app.host_agent --scan                          # just print what it finds

Settings come from the command line, then the environment (CASHPILOT_UI_URL,
CASHPILOT_API_KEY, CASHPILOT_WORKER_NAME), then ``agent.json`` in the data folder
(%APPDATA%\\CashPilot\\agent on Windows, ~/.config/cashpilot-agent elsewhere),
which ``--save`` writes. The first heartbeat enrols the computer with the shared
key; the UI's own key for it is kept in that folder as ``worker_key``.

Only the standard library and PyYAML, so it packs into one small .exe
(.github/workflows/host-agent.yml).
"""

from __future__ import annotations

import argparse
import contextlib
import json
import logging
import os
import platform
import socket
import sys
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path
from typing import Any

try:
    from app import host_detect
except ImportError:  # run as a loose script next to host_detect.py
    import host_detect  # type: ignore[no-redef]

AGENT_VERSION = "1.0.0"
HEARTBEAT_EVERY = 60.0
SCAN_EVERY = 300.0

logger = logging.getLogger("cashpilot.agent")


def _bundle_dir() -> Path:
    """Where the bundled catalog lives: next to the .exe when frozen."""
    if getattr(sys, "frozen", False):
        return Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent))
    return Path(__file__).resolve().parents[1]


def data_dir() -> Path:
    if sys.platform == "win32":
        base = Path(os.environ.get("APPDATA") or Path.home() / "AppData" / "Roaming")
        return base / "CashPilot" / "agent"
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "CashPilot" / "agent"
    return Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config") / "cashpilot-agent"


def load_rules(services_dir: Path | None = None) -> dict[str, dict[str, Any]]:
    """slug -> detect block, read straight from services/*/*.yml."""
    import yaml

    folder = services_dir or (_bundle_dir() / "services")
    services: list[dict[str, Any]] = []
    for path in sorted(folder.glob("*/*.yml")):
        if path.name.startswith("_") or path.parent.name.startswith("_"):
            continue
        try:
            data = yaml.safe_load(path.read_text(encoding="utf-8"))
        except (OSError, yaml.YAMLError) as exc:
            logger.warning("Skipping %s: %s", path.name, exc)
            continue
        if isinstance(data, dict):
            services.append(data)
    return host_detect.rules_from_catalog(services)


class Agent:
    def __init__(self, ui_url: str, api_key: str, name: str, folder: Path, rules: dict[str, dict[str, Any]]):
        self.ui_url = ui_url.rstrip("/")
        self.api_key = api_key
        self.name = name
        self.folder = folder
        self.rules = rules
        self.folder.mkdir(parents=True, exist_ok=True)
        self.client_id = self._read_or_make("client_id", lambda: f"host-{uuid.uuid4()}")
        self.worker_key = self._read("worker_key")
        self._apps: list[dict[str, Any]] = []
        self._scanned = 0.0

    # -- state in the data folder ------------------------------------------
    def _read(self, name: str) -> str | None:
        with contextlib.suppress(OSError):
            value = (self.folder / name).read_text(encoding="utf-8").strip()
            return value or None
        return None

    def _write(self, name: str, value: str) -> bool:
        path = self.folder / name
        try:
            tmp = path.with_suffix(".tmp")
            tmp.write_text(value, encoding="utf-8")
            with contextlib.suppress(OSError):
                os.chmod(tmp, 0o600)
            os.replace(tmp, path)
            return True
        except OSError as exc:
            logger.error("Could not save %s: %s", name, exc)
            return False

    def _read_or_make(self, name: str, make: Any) -> str:
        value = self._read(name)
        if not value:
            value = make()
            self._write(name, value)
        return value

    # -- the report --------------------------------------------------------
    def apps(self) -> list[dict[str, Any]]:
        now = time.monotonic()
        if not self._scanned or now - self._scanned >= SCAN_EVERY:
            try:
                self._apps = host_detect.scan(self.rules)
            except Exception as exc:  # noqa: BLE001 - keep the last list rather than stop reporting
                logger.warning("Scan failed: %s", exc)
            self._scanned = now
        return self._apps

    def payload(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "client_id": self.client_id,
            "url": "",
            "containers": [],
            "apps": self.apps(),
            "system_info": {
                "device_type": "host",
                "os": f"{platform.system()} {platform.release()}",
                "arch": platform.machine(),
                "hostname": socket.gethostname(),
                "version": AGENT_VERSION,
                "agent": "cashpilot-host-agent",
                "host_detect": {"services": len(self.rules)},
            },
        }

    def heartbeat(self) -> bool:
        key = self.worker_key or self.api_key
        body = json.dumps(self.payload()).encode("utf-8")
        request = urllib.request.Request(
            f"{self.ui_url}/api/workers/heartbeat",
            data=body,
            method="POST",
            headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"},
        )
        try:
            with urllib.request.urlopen(request, timeout=20) as resp:  # noqa: S310 - the operator's own UI
                reply = json.loads(resp.read().decode("utf-8") or "{}")
        except urllib.error.HTTPError as exc:
            if exc.code == 401:
                logger.error(
                    "The UI refused this computer's key (401). Check --api-key, or remove %s "
                    "if the computer was removed from the fleet.",
                    self.folder / "worker_key",
                )
            else:
                logger.error("Heartbeat failed: HTTP %s", exc.code)
            return False
        except (urllib.error.URLError, OSError, ValueError) as exc:
            logger.error("Could not reach the UI at %s: %s", self.ui_url, exc)
            return False
        issued = reply.get("worker_key") if isinstance(reply, dict) else None
        # Taken only while still on the shared key, as the Docker worker does:
        # an enrolled agent that is handed a key can only be talking to an impostor.
        if isinstance(issued, str) and issued and self.worker_key is None and self._write("worker_key", issued):
            self.worker_key = issued
            logger.info("Enrolled with the UI; this computer now uses its own key")
        found = ", ".join(a["slug"] for a in self._apps) or "nothing yet"
        logger.info("Reported to %s: %s", self.ui_url, found)
        return True

    def run_forever(self) -> None:
        logger.info("CashPilot host agent %s watching %d services", AGENT_VERSION, len(self.rules))
        while True:
            started = time.monotonic()
            self.heartbeat()
            time.sleep(max(5.0, HEARTBEAT_EVERY - (time.monotonic() - started)))


def _settings(args: argparse.Namespace, folder: Path) -> dict[str, str]:
    saved: dict[str, str] = {}
    with contextlib.suppress(OSError, ValueError):
        loaded = json.loads((folder / "agent.json").read_text(encoding="utf-8"))
        if isinstance(loaded, dict):
            saved = {k: str(v) for k, v in loaded.items() if isinstance(v, str | int)}
    return {
        "ui_url": args.ui_url or os.environ.get("CASHPILOT_UI_URL") or saved.get("ui_url", ""),
        "api_key": args.api_key or os.environ.get("CASHPILOT_API_KEY") or saved.get("api_key", ""),
        "name": args.name or os.environ.get("CASHPILOT_WORKER_NAME") or saved.get("name") or socket.gethostname(),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="cashpilot-agent", description=__doc__.split("\n\n")[0])
    parser.add_argument("--ui-url", help="the CashPilot UI, e.g. http://192.168.1.10:8080")
    parser.add_argument("--api-key", help="the fleet's CASHPILOT_API_KEY (only needed for the first run)")
    parser.add_argument("--name", help="how this computer is named in the Fleet page (default: hostname)")
    parser.add_argument("--services", type=Path, help="a services/ folder to read instead of the bundled one")
    parser.add_argument("--scan", action="store_true", help="print what is found as JSON and exit")
    parser.add_argument("--once", action="store_true", help="send one heartbeat and exit")
    parser.add_argument("--save", action="store_true", help="remember --ui-url, --api-key and --name")
    parser.add_argument("--data-dir", type=Path, help=f"where state is kept (default: {data_dir()})")
    parser.add_argument("-v", "--verbose", action="store_true")
    args = parser.parse_args(argv)

    folder = args.data_dir or data_dir()
    log_handlers: list[logging.Handler] = [logging.StreamHandler()]
    with contextlib.suppress(OSError):
        folder.mkdir(parents=True, exist_ok=True)
        log_handlers.append(logging.FileHandler(folder / "agent.log", encoding="utf-8"))
    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
        handlers=log_handlers,
    )

    rules = load_rules(args.services)
    if args.scan:
        print(json.dumps(host_detect.scan(rules), indent=2))
        return 0

    settings = _settings(args, folder)
    if not settings["ui_url"] or not (settings["api_key"] or (folder / "worker_key").exists()):
        parser.error("--ui-url and --api-key are needed the first time (or set CASHPILOT_UI_URL and CASHPILOT_API_KEY)")
    if args.save:
        agent_file = folder / "agent.json"
        agent_file.write_text(json.dumps(settings, indent=2), encoding="utf-8")
        with contextlib.suppress(OSError):
            os.chmod(agent_file, 0o600)

    agent = Agent(settings["ui_url"], settings["api_key"], settings["name"], folder, rules)
    if args.once:
        return 0 if agent.heartbeat() else 1
    try:
        agent.run_forever()
    except KeyboardInterrupt:
        return 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
