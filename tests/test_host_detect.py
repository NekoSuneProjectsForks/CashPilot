"""The host scan (app/host_detect.py), the agent (app/host_agent.py) and how the UI files their reports."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from app import catalog, host_agent, host_detect, placement

GRASS_EXT = "ilehaonighjijnmpnagapkhpcdbhclfg"


def test_every_catalog_detect_block_is_valid():
    for path in sorted(Path(catalog.SERVICES_DIR).glob("*/*.yml")):
        if path.parent.name.startswith("_"):
            continue
        import yaml

        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        assert host_detect.validate_detect(data.get("detect"), path.name) == [], path.name


def test_catalog_rules_include_extension_and_desktop_services():
    rules = host_detect.rules_from_catalog(catalog.load_services())
    for slug in ("grass", "honeygain", "bless", "hivello", "gaimin", "nicehash"):
        assert slug in rules, slug
    assert GRASS_EXT in rules["grass"]["extensions"]["chromium"]


@pytest.mark.parametrize(
    "detect",
    [
        "nope",
        {"windows": {"processes": "Honeygain"}},
        {"windows": {"bogus": ["x"]}},
        {"windows": {"installed": ["("]}},
        {"extensions": {"chromium": ["not-an-id"]}},
        {"extensions": {"safari": ["x"]}},
        {"android": {"packages": ["no dots"]}},
        {"plan9": {}},
    ],
)
def test_bad_detect_blocks_are_refused(detect):
    assert host_detect.validate_detect(detect, "x.yml")


def _chrome_profile(home: Path, ext_id: str, *, disabled: bool = False) -> None:
    profile = home / ".config" / "google-chrome" / "Default"
    (profile / "Extensions" / ext_id / "1.0").mkdir(parents=True)
    prefs = {"extensions": {"settings": {ext_id: {"state": 0 if disabled else 1}}}}
    (profile / "Preferences").write_text(json.dumps(prefs), encoding="utf-8")


def test_scan_finds_a_chromium_extension_and_its_running_browser(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path))
    _chrome_profile(tmp_path, GRASS_EXT)
    monkeypatch.setattr(host_detect, "running_processes", lambda plat=None: {"chrome", "bash"})
    monkeypatch.setattr(host_detect, "installed_programs", lambda plat=None: [])
    rules = {"grass": {"extensions": {"chromium": [GRASS_EXT]}}}
    [found] = host_detect.scan(rules, "linux")
    assert found["slug"] == "grass"
    assert found["kind"] == "extension"
    assert found["browsers"] == ["Chrome"]
    assert found["running"] is True


def test_extension_with_its_browser_closed_is_installed_not_running(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path))
    _chrome_profile(tmp_path, GRASS_EXT)
    monkeypatch.setattr(host_detect, "running_processes", lambda plat=None: {"bash"})
    monkeypatch.setattr(host_detect, "installed_programs", lambda plat=None: [])
    [found] = host_detect.scan({"grass": {"extensions": {"chromium": [GRASS_EXT]}}}, "linux")
    assert found["running"] is False


def test_a_disabled_extension_is_not_reported(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path))
    _chrome_profile(tmp_path, GRASS_EXT, disabled=True)
    monkeypatch.setattr(host_detect, "running_processes", lambda plat=None: {"chrome"})
    monkeypatch.setattr(host_detect, "installed_programs", lambda plat=None: [])
    assert host_detect.scan({"grass": {"extensions": {"chromium": [GRASS_EXT]}}}, "linux") == []


def test_firefox_addon_is_found(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path))
    profile = tmp_path / ".mozilla" / "firefox" / "abc.default"
    profile.mkdir(parents=True)
    (profile / "extensions.json").write_text(json.dumps({"addons": [{"id": "x@y", "active": True}]}), encoding="utf-8")
    monkeypatch.setattr(host_detect, "running_processes", lambda plat=None: {"firefox"})
    monkeypatch.setattr(host_detect, "installed_programs", lambda plat=None: [])
    [found] = host_detect.scan({"svc": {"extensions": {"firefox": ["x@y"]}}}, "linux")
    assert found["browsers"] == ["Firefox"] and found["running"] is True


def test_desktop_app_running_installed_and_absent(monkeypatch):
    monkeypatch.setattr(host_detect, "running_processes", lambda plat=None: {"honeygain"})
    monkeypatch.setattr(host_detect, "installed_programs", lambda plat=None: ["Honeygain 1.2", "Wipter"])
    rules = {
        "honeygain": {"windows": {"processes": ["Honeygain.exe"], "installed": ["^Honeygain"]}},
        "wipter": {"windows": {"processes": ["Wipter"], "installed": ["^Wipter"]}},
        "salad": {"windows": {"processes": ["Salad"], "installed": ["^Salad"]}},
    }
    found = {a["slug"]: a for a in host_detect.scan(rules, "win32")}
    assert found["honeygain"]["running"] is True
    assert found["wipter"]["running"] is False
    assert "salad" not in found


def test_unreadable_process_list_is_unknown_not_stopped(monkeypatch):
    monkeypatch.setattr(host_detect, "running_processes", lambda plat=None: None)
    monkeypatch.setattr(host_detect, "installed_programs", lambda plat=None: ["Honeygain"])
    [found] = host_detect.scan(
        {"honeygain": {"windows": {"processes": ["Honeygain"], "installed": ["Honeygain"]}}}, "win32"
    )
    assert found["running"] is None


def test_unset_environment_variable_never_matches_a_literal_path():
    assert host_detect._expand("%CASHPILOT_SURELY_UNSET%\\Foo") == []


def test_sanitize_apps_keeps_only_known_fields():
    clean = host_detect.sanitize_apps(
        [{"slug": "grass", "running": True, "browsers": ["Chrome"], "path": "C:\\Users\\me"}, {"slug": "BAD SLUG"}, "x"]
    )
    assert clean == [{"slug": "grass", "running": True, "browsers": ["Chrome"]}]


def test_reported_includes_host_agent_and_docker_worker_apps():
    workers = [
        {
            "id": 1,
            "name": "pc",
            "status": "online",
            "system_info": json.dumps({"device_type": "host"}),
            "apps": json.dumps([{"slug": "grass", "running": True}]),
            "containers": "[]",
        },
        {
            "id": 2,
            "name": "server",
            "status": "online",
            "system_info": json.dumps({"docker_available": True}),
            "apps": json.dumps([{"slug": "honeygain", "running": False}]),
            "containers": json.dumps([{"slug": "earnapp", "status": "running"}]),
        },
    ]
    rows = {(r["slug"], r["worker_id"]): r for r in placement.reported(workers)}
    assert rows[("grass", 1)]["host_app"] and rows[("grass", 1)]["status"] == "running"
    assert rows[("honeygain", 2)]["status"] == "stopped"
    assert rows[("earnapp", 2)]["status"] == "running"
    assert not placement.is_blind(workers[0])


def test_agent_enrols_once_and_keeps_its_key(tmp_path, monkeypatch):
    agent = host_agent.Agent("http://ui:8080/", "shared", "pc", tmp_path, {})
    monkeypatch.setattr(host_detect, "scan", lambda rules, plat=None: [{"slug": "grass", "running": True}])
    sent = []

    class Resp:
        def __init__(self, body):
            self.body = body

        def read(self):
            return json.dumps(self.body).encode()

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

    def fake_urlopen(request, timeout):
        sent.append((request.full_url, request.get_header("Authorization"), json.loads(request.data)))
        return Resp({"status": "ok", "worker_key": "own-key"})

    monkeypatch.setattr(host_agent.urllib.request, "urlopen", fake_urlopen)
    assert agent.heartbeat() and agent.heartbeat()
    assert sent[0][0] == "http://ui:8080/api/workers/heartbeat"
    assert sent[0][1] == "Bearer shared" and sent[1][1] == "Bearer own-key"
    assert sent[0][2]["system_info"]["device_type"] == "host"
    assert sent[0][2]["apps"] == [{"slug": "grass", "running": True}]
    assert (tmp_path / "worker_key").read_text() == "own-key"
    # A key offered after enrolment is ignored.
    assert host_agent.Agent("http://ui", "shared", "pc", tmp_path, {}).worker_key == "own-key"


def test_agent_reads_the_bundled_catalog():
    rules = host_agent.load_rules()
    assert "grass" in rules and "hivello" in rules


def test_shm_size_and_tty_rules():
    from app import orchestrator

    assert orchestrator.parse_shm_size("2g") == 2 * 1024**3
    assert orchestrator.parse_shm_size("512m") == 512 * 1024**2
    for bad in ("5g", "0m", "2gb", 2, None, "lots"):
        assert orchestrator.parse_shm_size(bad) is None
    theta = catalog.get_service("theta-edge")
    assert theta["docker"]["tty"] is True and theta["docker"]["platforms"] == ["linux/amd64"]
    assert catalog.get_service("wipter")["docker"]["shm_size"] == "2g"


def test_theta_is_a_supported_chain_and_tfuel_is_priced():
    from app import exchange_rates, onchain

    assert onchain.address_looks_valid("theta", "0x16b1cF8999690BC3cCEAe471DC3B870E0a6Dbc3F")
    assert not onchain.address_looks_valid("theta", "0x123")
    assert exchange_rates.CRYPTO_IDS["TFUEL"] == "theta-fuel"


def test_theta_edge_collector_reads_the_wallet_balance(monkeypatch):
    import asyncio
    from decimal import Decimal

    from app import onchain
    from app.collectors import COLLECTOR_MAP
    from app.collectors.theta_edge import ThetaEdgeCollector

    assert COLLECTOR_MAP["theta-edge"] is ThetaEdgeCollector

    async def fake_balance(chain, address, client=None):
        assert chain == "theta"
        return {"state": onchain.KNOWN, "amount": Decimal("12.5"), "detail": None}

    monkeypatch.setattr(onchain, "balance", fake_balance)
    result = asyncio.run(ThetaEdgeCollector("0x16b1cF8999690BC3cCEAe471DC3B870E0a6Dbc3F").collect())
    assert result.error is None and result.balance == 12.5 and result.currency == "TFUEL"

    async def unreachable(chain, address, client=None):
        return {"state": onchain.UNREACHABLE, "amount": None, "detail": "down"}

    monkeypatch.setattr(onchain, "balance", unreachable)
    result = asyncio.run(ThetaEdgeCollector("0x16b1cF8999690BC3cCEAe471DC3B870E0a6Dbc3F").collect())
    assert result.error  # never a silent zero
    bad = asyncio.run(ThetaEdgeCollector("nope").collect())
    assert bad.error
