"""Find the earning apps and browser extensions that run on this computer.

Docker workers only see containers. Most earners also ship a desktop app
(Windows, macOS, Linux) or a browser extension, and those run outside Docker
where CashPilot never deployed them. This module looks for them on the machine
it runs on, from the ``detect:`` block of each catalog entry
(services/_schema.yml), and reports one entry per service it found:

    {"slug": "honeygain", "running": True, "installed": True,
     "kind": "app", "via": ["process"], "browsers": []}

``running`` is three-valued like the Android client's: True (a process or a
running browser that has the extension enabled), False (installed but not
running) and None (nothing could be read). Only services that were FOUND are
reported: an absent service is simply not in the list.

Standard library only, so the Windows agent (app/host_agent.py) packs small.
Nothing here writes anywhere or sends anything: it only reads process lists,
the installed-programs list and the browsers' own profile folders, and returns
service slugs, never paths, profile names or extension settings.
"""

from __future__ import annotations

import contextlib
import glob
import json
import logging
import os
import re
import subprocess
import sys
from collections.abc import Iterable
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

#: The platform keys a ``detect`` block may hold, by sys.platform prefix.
_OS_KEY = {"win32": "windows", "darwin": "macos", "linux": "linux"}

#: Extension stores, as named in ``detect.extensions``.
EXTENSION_STORES = ("chromium", "firefox")

#: Keys allowed under each OS in a ``detect`` block.
OS_RULE_KEYS = ("processes", "installed", "paths")


def os_key(platform: str | None = None) -> str:
    plat = platform or sys.platform
    for prefix, key in _OS_KEY.items():
        if plat.startswith(prefix):
            return key
    return "linux"


# ---------------------------------------------------------------------------
# Catalog rules
# ---------------------------------------------------------------------------


def validate_detect(detect: Any, name: str) -> list[str]:
    """Shape errors in one entry's ``detect`` block (empty = fine)."""
    errors: list[str] = []
    if detect is None:
        return errors
    if not isinstance(detect, dict):
        return [f"{name}: detect must be a mapping"]
    allowed = {"windows", "macos", "linux", "android", "extensions"}
    extra = set(detect) - allowed
    if extra:
        errors.append(f"{name}: detect has unknown keys {sorted(extra)}")
    for os_name in ("windows", "macos", "linux"):
        rules = detect.get(os_name)
        if rules is None:
            continue
        if not isinstance(rules, dict):
            errors.append(f"{name}: detect.{os_name} must be a mapping")
            continue
        bad = set(rules) - set(OS_RULE_KEYS)
        if bad:
            errors.append(f"{name}: detect.{os_name} has unknown keys {sorted(bad)}")
        for key in OS_RULE_KEYS:
            values = rules.get(key)
            if values is None:
                continue
            if not isinstance(values, list) or not all(isinstance(v, str) and v.strip() for v in values):
                errors.append(f"{name}: detect.{os_name}.{key} must be a list of non-empty strings")
                continue
            if key == "installed":
                for pattern in values:
                    try:
                        re.compile(pattern)
                    except re.error as exc:
                        errors.append(f"{name}: detect.{os_name}.installed {pattern!r} is not a regex ({exc})")
    android = detect.get("android")
    if android is not None:
        packages = android.get("packages") if isinstance(android, dict) else None
        if not isinstance(packages, list) or not all(
            isinstance(p, str) and re.fullmatch(r"[A-Za-z][\w]*(\.[A-Za-z_][\w]*)+", p) for p in packages
        ):
            errors.append(f"{name}: detect.android.packages must be a list of Android package names")
    extensions = detect.get("extensions")
    if extensions is not None:
        if not isinstance(extensions, dict):
            errors.append(f"{name}: detect.extensions must be a mapping")
        else:
            bad = set(extensions) - set(EXTENSION_STORES)
            if bad:
                errors.append(f"{name}: detect.extensions has unknown stores {sorted(bad)}")
            chromium = extensions.get("chromium")
            if chromium is not None and (
                not isinstance(chromium, list)
                or not all(isinstance(i, str) and re.fullmatch(r"[a-p]{32}", i) for i in chromium)
            ):
                errors.append(f"{name}: detect.extensions.chromium must list 32-letter Chrome Web Store ids")
            firefox = extensions.get("firefox")
            if firefox is not None and (
                not isinstance(firefox, list) or not all(isinstance(i, str) and i.strip() for i in firefox)
            ):
                errors.append(f"{name}: detect.extensions.firefox must list add-on ids")
    return errors


def rules_from_catalog(services: Iterable[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """slug -> detect block, for the services that declare a valid one."""
    rules: dict[str, dict[str, Any]] = {}
    for svc in services:
        slug = svc.get("slug")
        detect = svc.get("detect")
        if not slug or not isinstance(detect, dict):
            continue
        if svc.get("status") in ("dead", "dropped"):
            continue
        if validate_detect(detect, str(slug)):
            continue
        rules[str(slug)] = detect
    return rules


# ---------------------------------------------------------------------------
# What the machine has
# ---------------------------------------------------------------------------


def _norm(name: str) -> str:
    """A process or program name, compared case-insensitively without .exe/.app."""
    base = os.path.basename(name.strip().strip('"'))
    base = re.sub(r"\.(exe|app|appimage)$", "", base, flags=re.IGNORECASE)
    return base.lower()


def _run(cmd: list[str], timeout: float = 15) -> str:
    kwargs: dict[str, Any] = {"capture_output": True, "text": True, "timeout": timeout}
    if sys.platform == "win32":
        # No console window flashing up from a windowed agent.
        kwargs["creationflags"] = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    try:
        return subprocess.run(cmd, check=False, **kwargs).stdout or ""  # noqa: S603 - fixed argv
    except (OSError, subprocess.SubprocessError) as exc:
        logger.debug("Could not run %s: %s", cmd[0], exc)
        return ""


def running_processes(platform: str | None = None) -> set[str] | None:
    """Normalised names of every running process, or None when unreadable."""
    plat = os_key(platform)
    names: set[str] = set()
    if plat == "windows":
        out = _run(["tasklist", "/fo", "csv", "/nh"])
        if not out:
            return None
        for line in out.splitlines():
            first = line.split('","', 1)[0].strip().strip('"')
            if first:
                names.add(_norm(first))
        return names
    if plat == "linux" and os.path.isdir("/proc"):
        for pid in os.listdir("/proc"):
            if not pid.isdigit():
                continue
            with contextlib.suppress(OSError):
                names.add(_norm(Path(f"/proc/{pid}/comm").read_text(encoding="utf-8", errors="replace")))
            with contextlib.suppress(OSError):
                raw = Path(f"/proc/{pid}/cmdline").read_bytes().split(b"\0", 1)[0]
                if raw:
                    names.add(_norm(raw.decode("utf-8", errors="replace")))
        return names or None
    out = _run(["ps", "-axo", "comm="])
    if not out:
        return None
    for line in out.splitlines():
        line = line.strip()
        if not line:
            continue
        names.add(_norm(line))
        # /Applications/Foo Bar.app/Contents/MacOS/foo -> "foo bar" too
        match = re.search(r"/([^/]+)\.app/", line)
        if match:
            names.add(_norm(match.group(1)))
    return names


def installed_programs(platform: str | None = None) -> list[str] | None:
    """Display names of installed programs, or None when this OS keeps no list."""
    plat = os_key(platform)
    if plat == "windows":
        return _windows_uninstall_names()
    if plat == "macos":
        names: list[str] = []
        for folder in ("/Applications", os.path.expanduser("~/Applications")):
            with contextlib.suppress(OSError):
                names.extend(entry[:-4] for entry in os.listdir(folder) if entry.endswith(".app"))
        return names
    names = []
    for folder in (
        "/usr/share/applications",
        os.path.expanduser("~/.local/share/applications"),
        "/var/lib/flatpak/exports/share/applications",
    ):
        with contextlib.suppress(OSError):
            names.extend(entry[:-8] for entry in os.listdir(folder) if entry.endswith(".desktop"))
    return names


def _windows_uninstall_names() -> list[str] | None:
    try:
        import winreg  # type: ignore[import-not-found]
    except ImportError:
        return None
    roots = [
        (winreg.HKEY_LOCAL_MACHINE, r"Software\Microsoft\Windows\CurrentVersion\Uninstall"),
        (winreg.HKEY_LOCAL_MACHINE, r"Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall"),
        (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Uninstall"),
    ]
    names: list[str] = []
    for hive, path in roots:
        try:
            key = winreg.OpenKey(hive, path)
        except OSError:
            continue
        with key:
            index = 0
            while True:
                try:
                    sub_name = winreg.EnumKey(key, index)
                except OSError:
                    break
                index += 1
                try:
                    with winreg.OpenKey(key, sub_name) as sub:
                        value, _ = winreg.QueryValueEx(sub, "DisplayName")
                        if isinstance(value, str) and value.strip():
                            names.append(value.strip())
                except OSError:
                    continue
    return names


def _expand(path: str) -> list[str]:
    expanded = os.path.expanduser(os.path.expandvars(path))
    if "%" in expanded or "$" in expanded:
        # A variable this machine does not set: never match a literal "%X%".
        return []
    return (
        glob.glob(expanded) if any(ch in expanded for ch in "*?[") else ([expanded] if os.path.exists(expanded) else [])
    )


# ---------------------------------------------------------------------------
# Browsers
# ---------------------------------------------------------------------------

#: browser label -> (process names, profile roots per OS). A root that holds
#: an "Extensions" folder itself (Opera) is its own profile.
_CHROMIUM_BROWSERS: dict[str, tuple[tuple[str, ...], dict[str, tuple[str, ...]]]] = {
    "Chrome": (
        ("chrome", "google chrome"),
        {
            "windows": (r"%LOCALAPPDATA%\Google\Chrome\User Data", r"%LOCALAPPDATA%\Google\Chrome Beta\User Data"),
            "macos": ("~/Library/Application Support/Google/Chrome",),
            "linux": ("~/.config/google-chrome", "~/.config/google-chrome-beta"),
        },
    ),
    "Edge": (
        ("msedge", "microsoft edge"),
        {
            "windows": (r"%LOCALAPPDATA%\Microsoft\Edge\User Data",),
            "macos": ("~/Library/Application Support/Microsoft Edge",),
            "linux": ("~/.config/microsoft-edge",),
        },
    ),
    "Brave": (
        ("brave", "brave browser"),
        {
            "windows": (r"%LOCALAPPDATA%\BraveSoftware\Brave-Browser\User Data",),
            "macos": ("~/Library/Application Support/BraveSoftware/Brave-Browser",),
            "linux": ("~/.config/BraveSoftware/Brave-Browser",),
        },
    ),
    "Opera": (
        ("opera", "opera gx", "launcher"),
        {
            "windows": (r"%APPDATA%\Opera Software\Opera Stable", r"%APPDATA%\Opera Software\Opera GX Stable"),
            "macos": ("~/Library/Application Support/com.operasoftware.Opera",),
            "linux": ("~/.config/opera",),
        },
    ),
    "Vivaldi": (
        ("vivaldi",),
        {
            "windows": (r"%LOCALAPPDATA%\Vivaldi\User Data",),
            "macos": ("~/Library/Application Support/Vivaldi",),
            "linux": ("~/.config/vivaldi",),
        },
    ),
    "Chromium": (
        ("chromium", "chromium-browser"),
        {
            "windows": (r"%LOCALAPPDATA%\Chromium\User Data",),
            "macos": ("~/Library/Application Support/Chromium",),
            "linux": ("~/.config/chromium", "~/snap/chromium/common/chromium"),
        },
    ),
}

_FIREFOX = (
    ("firefox", "firefox-bin"),
    {
        "windows": (r"%APPDATA%\Mozilla\Firefox\Profiles",),
        "macos": ("~/Library/Application Support/Firefox/Profiles",),
        "linux": ("~/.mozilla/firefox", "~/snap/firefox/common/.mozilla/firefox"),
    },
)


def _chromium_profiles(root: str) -> list[Path]:
    base = Path(root)
    if (base / "Extensions").is_dir():
        return [base]
    profiles: list[Path] = []
    with contextlib.suppress(OSError):
        for entry in base.iterdir():
            if (entry.name == "Default" or entry.name.startswith("Profile ")) and (entry / "Extensions").is_dir():
                profiles.append(entry)
    return profiles


def _chromium_disabled(profile: Path, ext_id: str) -> bool:
    """Whether the profile's own preferences say the extension is turned off."""
    for name in ("Secure Preferences", "Preferences"):
        try:
            data = json.loads((profile / name).read_text(encoding="utf-8", errors="replace"))
        except (OSError, ValueError):
            continue
        settings = ((data.get("extensions") or {}).get("settings") or {}).get(ext_id)
        if not isinstance(settings, dict):
            continue
        if settings.get("disable_reasons"):
            return True
        return settings.get("state") == 0
    return False


def chromium_extensions(platform: str | None = None) -> dict[str, list[str]]:
    """extension id -> browsers where it is installed and enabled."""
    plat = os_key(platform)
    found: dict[str, list[str]] = {}
    for label, (_procs, roots) in _CHROMIUM_BROWSERS.items():
        for root in roots.get(plat, ()):
            for path in _expand(root):
                for profile in _chromium_profiles(path):
                    with contextlib.suppress(OSError):
                        for entry in (profile / "Extensions").iterdir():
                            if re.fullmatch(r"[a-p]{32}", entry.name) and not _chromium_disabled(profile, entry.name):
                                browsers = found.setdefault(entry.name, [])
                                if label not in browsers:
                                    browsers.append(label)
    return found


def firefox_extensions(platform: str | None = None) -> dict[str, list[str]]:
    """add-on id -> ["Firefox"] for every active add-on in any profile."""
    plat = os_key(platform)
    found: dict[str, list[str]] = {}
    for root in _FIREFOX[1].get(plat, ()):
        for path in _expand(root):
            for profile in glob.glob(os.path.join(path, "*")):
                try:
                    data = json.loads(Path(profile, "extensions.json").read_text(encoding="utf-8", errors="replace"))
                except (OSError, ValueError):
                    continue
                for addon in data.get("addons") or []:
                    if isinstance(addon, dict) and addon.get("id") and addon.get("active", True):
                        found.setdefault(str(addon["id"]), ["Firefox"])
    return found


def _browser_running(label: str, processes: set[str] | None) -> bool | None:
    if processes is None:
        return None
    names = _FIREFOX[0] if label == "Firefox" else _CHROMIUM_BROWSERS[label][0]
    return any(n in processes for n in names)


# ---------------------------------------------------------------------------
# The scan
# ---------------------------------------------------------------------------


def _matches_process(tokens: Iterable[str], processes: set[str]) -> bool:
    for token in tokens:
        want = _norm(token)
        if want and want in processes:
            return True
    return False


def scan(rules: dict[str, dict[str, Any]], platform: str | None = None) -> list[dict[str, Any]]:
    """One entry per service found on this machine, sorted by slug."""
    plat = os_key(platform)
    processes = running_processes(plat)
    programs = installed_programs(plat)
    chromium = (
        chromium_extensions(plat) if any((r.get("extensions") or {}).get("chromium") for r in rules.values()) else {}
    )
    firefox = (
        firefox_extensions(plat) if any((r.get("extensions") or {}).get("firefox") for r in rules.values()) else {}
    )

    results: list[dict[str, Any]] = []
    for slug, detect in sorted(rules.items()):
        via: list[str] = []
        installed = False
        app_running: bool | None = None
        os_rules = detect.get(plat) or {}

        if os_rules:
            if processes is not None and _matches_process(os_rules.get("processes") or [], processes):
                via.append("process")
                app_running = True
                installed = True
            for pattern in os_rules.get("installed") or []:
                if programs and any(re.search(pattern, p, re.IGNORECASE) for p in programs):
                    via.append("installed")
                    installed = True
                    break
            if any(_expand(p) for p in os_rules.get("paths") or []):
                via.append("path")
                installed = True
            if installed and app_running is None:
                app_running = False if processes is not None and os_rules.get("processes") else None

        browsers: list[str] = []
        ext = detect.get("extensions") or {}
        for ext_id in ext.get("chromium") or []:
            for label in chromium.get(ext_id, []):
                if label not in browsers:
                    browsers.append(label)
        for ext_id in ext.get("firefox") or []:
            if ext_id in firefox and "Firefox" not in browsers:
                browsers.append("Firefox")
        ext_running: bool | None = None
        if browsers:
            via.append("extension")
            states = [_browser_running(b, processes) for b in browsers]
            ext_running = (
                True if any(s is True for s in states) else (None if all(s is None for s in states) else False)
            )

        if not installed and not browsers:
            continue
        running_states = [s for s in (app_running, ext_running) if s is not None]
        running: bool | None = any(running_states) if running_states else None
        kind = "app+extension" if installed and browsers else ("extension" if browsers else "app")
        results.append(
            {
                "slug": slug,
                "running": running,
                "installed": True,
                "kind": kind,
                "via": via,
                "browsers": browsers,
            }
        )
    return results


def sanitize_apps(apps: Any) -> list[dict[str, Any]]:
    """Keep only the fields the UI uses from a reported app list (UI side)."""
    out: list[dict[str, Any]] = []
    if not isinstance(apps, list):
        return out
    for entry in apps[:500]:
        if not isinstance(entry, dict):
            continue
        slug = entry.get("slug")
        if not isinstance(slug, str) or not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,63}", slug):
            continue
        running = entry.get("running")
        clean: dict[str, Any] = {"slug": slug, "running": running if isinstance(running, bool) else None}
        for key in ("kind",):
            if isinstance(entry.get(key), str):
                clean[key] = entry[key][:32]
        for key in ("via", "browsers"):
            value = entry.get(key)
            if isinstance(value, list):
                clean[key] = [str(v)[:32] for v in value[:10] if isinstance(v, str)]
        for key in ("net_tx_24h", "net_rx_24h"):
            if isinstance(entry.get(key), int | float):
                clean[key] = entry[key]
        out.append(clean)
    return out
