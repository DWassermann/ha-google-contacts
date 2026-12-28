"""Security checks of the running integration and of the repository itself."""

import ast
import json
import logging
import re
import stat
import subprocess
from pathlib import Path

import pytest
import yaml
from homeassistant.components import websocket_api

from custom_components.google_contacts_sync.const import DOMAIN
from custom_components.google_contacts_sync.page import DATA_PAGE

from .conftest import CONNECTIONS, GROUPS, person

IBAN = "DE89370400440532013000"  # The well-known example
ROOT = Path(__file__).parent.parent
CODE = ROOT / "custom_components" / DOMAIN
WORKFLOWS = sorted((ROOT / ".github" / "workflows").glob("*.yml"))

# Commands that only read. Every other one has to be refused to other users.
READS = {"subscribe", "suggestions", "locate"}
WRITES = {
    "save": {"changes": {"note": "x"}},
    "delete": {"contact_id": "people/c1"},
    "photo": {"contact_id": "people/c1", "remove": True},
    "merge_preview": {"ids": ["people/c1", "people/c2"]},
    "merge": {"ids": ["people/c1", "people/c2"], "seen": {}},
    "dismiss": {"ids": ["people/c1", "people/c2"]},
    "link": {"ids": ["people/c1", "people/c2"]},
    "ignore": {"key": f"keep:people/c1|people/c2:{'0' * 16}"},
    "undo": {"backup_id": "x"},
    "address_search": {"query": "Musterweg 1"},
    "address_complete": {},
    "address_apply": {
        "batch": "0" * 32,
        "items": [
            {
                "contact_id": "people/c1",
                "seen": "",
                "original": "x",
                "street": "",
                "postal_code": "",
                "city": "",
            }
        ],
    },
    "address_ignore": {"keys": [f"adr:people/c1:{'0' * 16}"]},
}
HOSTS = {
    "accounts.google.com",
    "console.cloud.google.com",
    "github.com",
    "nominatim.openstreetmap.org",
    "oauth2.googleapis.com",
    "openidconnect.googleapis.com",
    "people.googleapis.com",
    "photon.komoot.io",
    "www.googleapis.com",
}


@pytest.fixture
async def account(hass, aioclient_mock, make_entry):
    aioclient_mock.get(GROUPS, json={})
    aioclient_mock.get(
        CONNECTIONS,
        json={
            "connections": [
                person(1, "Erika Muster", phoneNumbers=[{"value": "0171 1234567"}]),
                person(
                    2,
                    "Max Muster",
                    userDefined=[{"key": "IBAN", "value": IBAN}],
                ),
            ],
            "nextSyncToken": "private-sync-token",
        },
    )
    entry = make_entry()
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


async def test_every_write_is_refused_to_others(
    hass, account, hass_ws_client, hass_admin_user, aioclient_mock
):
    commands = {
        name.removeprefix(f"{DOMAIN}/")
        for name in hass.data[websocket_api.DOMAIN]
        if name.startswith(f"{DOMAIN}/")
    }
    # A new command has to be added here, with a decision who may use it.
    assert commands == READS | set(WRITES)

    hass_admin_user.groups = []
    client = await hass_ws_client(hass)
    calls = aioclient_mock.call_count
    for command, data in WRITES.items():
        await client.send_json_auto_id(
            {"type": f"{DOMAIN}/{command}", "entry_id": account.entry_id, **data}
        )
        answer = await client.receive_json()
        assert not answer["success"], command
        assert answer["error"]["code"] == "unauthorized", command
        await client.send_json_auto_id(
            {"type": f"{DOMAIN}/{command}", "entry_id": "other", **data}
        )
        assert (await client.receive_json())["error"]["code"] == "not_found"
    assert aioclient_mock.call_count == calls


async def test_ibans_only_for_those_who_can_edit(
    hass, account, hass_ws_client, hass_admin_user
):
    async def seen():
        client = await hass_ws_client(hass)
        await client.send_json_auto_id({"type": f"{DOMAIN}/subscribe"})
        assert (await client.receive_json())["success"]
        event = (await client.receive_json())["event"]
        manifest = json.loads((CODE / "manifest.json").read_text())
        assert event["version"] == hass.data[DATA_PAGE].version
        contacts = event["contacts"]
        await client.send_json_auto_id({"type": f"{DOMAIN}/suggestions"})
        return contacts, json.dumps(await client.receive_json())

    contacts, _ = await seen()
    assert IBAN in json.dumps(contacts)
    # An action can be called by anyone, and its answer ends up in traces.
    answer = await hass.services.async_call(
        DOMAIN, "search", {"query": "max"}, blocking=True, return_response=True
    )
    assert len(answer["contacts"]) == 1
    assert IBAN not in json.dumps(answer)

    hass_admin_user.groups = []
    contacts, suggestions = await seen()
    assert len(contacts) == 2
    assert IBAN not in json.dumps(contacts) + suggestions


async def test_shared_account(hass, account, hass_ws_client, hass_admin_user):
    hass_admin_user.groups = []
    hass.states.async_set("person.joe", "home", {"user_id": hass_admin_user.id})
    hass.states.async_set("person.eve", "home", {"user_id": "someone else"})
    client = await hass_ws_client(hass)
    for editors, allowed in ((["person.eve"], False), (["person.joe"], True)):
        hass.config_entries.async_update_entry(account, options={"editors": editors})
        await hass.async_block_till_done()
        await client.send_json_auto_id(
            {
                "type": f"{DOMAIN}/dismiss",
                "entry_id": account.entry_id,
                "ids": ["people/c1", "people/c2"],
            }
        )
        assert (await client.receive_json())["success"] is allowed


async def test_nobody_is_let_in_without_signing_in(hass, account, hass_client_no_auth):
    client = await hass_client_no_auth()
    # The page itself is public, like all of Home Assistant's frontend, and holds no data.
    page = await (await client.get(f"/{DOMAIN}/panel.js")).text()
    assert "Muster" not in page
    assert (await client.get("/api/websocket")).status == 400
    assert (await client.get(f"/api/services/{DOMAIN}")).status in (401, 404, 405)


async def test_nothing_personal_in_states_or_logs(hass, account, caplog):
    caplog.set_level(logging.DEBUG)
    await account.runtime_data.async_refresh()
    await hass.async_block_till_done()
    states = json.dumps([s.as_dict() for s in hass.states.async_all()], default=str)
    ours = "\n".join(
        r.getMessage() for r in caplog.records if r.name.startswith("custom_components")
    )
    for private in (
        "Erika",
        "0171",
        IBAN,
        "token-jane",
        "private-sync-token",
        "refresh",
    ):
        assert private not in states
        assert private not in ours


def test_stores_are_private():
    for file in CODE.glob("*.py"):
        for node in ast.walk(ast.parse(file.read_text())):
            if isinstance(node, ast.Call) and getattr(node.func, "id", "") == "Store":
                private = {k.arg: ast.literal_eval(k.value) for k in node.keywords}
                assert private.get("private") is True, file.name


def test_no_dangerous_code():
    names = {"eval", "exec", "compile", "__import__", "open"}
    modules = {"subprocess", "pickle", "marshal", "ctypes", "socket", "shelve", "os"}
    for file in CODE.glob("*.py"):
        for node in ast.walk(ast.parse(file.read_text())):
            if isinstance(node, ast.Call):
                assert getattr(node.func, "id", "") not in names, file.name
                for word in node.keywords:
                    assert word.arg not in ("verify_ssl", "ssl", "shell"), file.name
            if isinstance(node, ast.Import):
                assert not {a.name.split(".")[0] for a in node.names} & modules
            if isinstance(node, ast.ImportFrom):
                assert (node.module or "").split(".")[0] not in modules
    page = (CODE / "panel.js").read_text()
    for pattern in (
        r"\beval\(",
        r"new Function",
        r"document\.write",
        r"\bfetch\(",
        r"XMLHttpRequest",
        r"\bimport\s*\(",
        r"^\s*import\s",
        r"<script",
        r"<iframe",
    ):
        assert not re.search(pattern, page, re.MULTILINE), pattern


def test_only_known_hosts():
    for file in CODE.glob("*.py"):
        text = file.read_text()
        assert not re.search(r"[\"']http://", text), file.name
        assert set(re.findall(r"https://([\w.-]+)", text)) <= HOSTS, file.name


def test_no_dependencies():
    manifest = json.loads((CODE / "manifest.json").read_text())
    assert manifest["requirements"] == []


def test_no_secrets_in_the_repository():
    patterns = [
        r"GOCSPX-[\w-]{10,}",  # Google client secret
        r"\d+-\w+\.apps\.googleusercontent\.com",
        r"ya29\.[\w-]{10,}",
        r"1//0[\w-]{20,}",  # Google refresh token
        r"AIza[\w-]{30,}",
        r"gh[pousr]_\w{20,}",
        r"github_pat_\w{20,}",
        r"eyJ[\w-]{10,}\.eyJ[\w-]{10,}\.",  # Home Assistant token
        r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
        r"/api/webhook/\w{16,}",
    ]
    files = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.split("\n")
    assert len(files) > 20
    for name in filter(None, files):
        file = ROOT / name
        if not file.is_file():
            continue
        assert not stat.S_IMODE(file.stat().st_mode) & 0o111, f"{name} is executable"
        assert file.suffix not in (".pem", ".key", ".env", ".p12"), name
        text = file.read_text(errors="ignore")
        if file == Path(__file__):
            continue
        for pattern in patterns:
            assert not re.search(pattern, text), f"{pattern} in {name}"


@pytest.mark.parametrize("file", WORKFLOWS, ids=lambda f: f.name)
def test_workflows(file):
    text = file.read_text()
    workflow = yaml.safe_load(text)
    triggers = workflow[True]  # YAML reads "on" as true.
    assert not {"pull_request_target", "workflow_run", "issue_comment"} & set(triggers)
    assert workflow["permissions"] == {"contents": "read"}
    for used in re.findall(r"uses:\s*(\S+)", text):
        assert used.startswith("./") or re.search(r"@[0-9a-f]{40}$", used), used
    assert "secrets." not in text
    for job in workflow["jobs"].values():
        if job.get("permissions", {}).get("contents") == "write":
            assert file.name in ("release.yml", "release-guard.yml")


def test_releases_only_from_main():
    workflow = yaml.safe_load((ROOT / ".github/workflows/release.yml").read_text())
    assert workflow[True] == {"push": {"branches": ["main"]}}
    release = workflow["jobs"]["release"]
    assert "github.ref == 'refs/heads/main'" in release["if"]
    assert set(release["needs"]) == {"tests", "security"}
    creates = [
        f.name for f in WORKFLOWS if "gh release create" in f.read_text(encoding="utf8")
    ]
    assert creates == ["release.yml"]


def test_protection_rules_match_the_checks():
    """A renamed check would otherwise block every merge."""
    names = set()
    for file in WORKFLOWS:
        workflow = yaml.safe_load(file.read_text())
        if "pull_request" not in workflow[True]:
            continue
        for job in workflow["jobs"].values():
            languages = job.get("strategy", {}).get("matrix", {}).get("language", [""])
            names |= {
                job["name"].replace("${{ matrix.language }}", x) for x in languages
            }
    rules = json.loads((ROOT / ".github/rulesets/main-checked.json").read_text())
    [checks] = [r for r in rules["rules"] if r["type"] == "required_status_checks"]
    required = {c["context"] for c in checks["parameters"]["required_status_checks"]}
    assert required <= names


def test_legal_texts_are_complete():
    license_text = (ROOT / "LICENSE").read_text()
    assert "Apache License" in license_text
    assert "7. Disclaimer of Warranty." in license_text
    assert "8. Limitation of Liability." in license_text
    readme = (ROOT / "README.md").read_text()
    for name in ("LICENSE", "DISCLAIMER.md", "PRIVACY.md", "SECURITY.md"):
        assert (ROOT / name).is_file()
        assert f"]({name})" in readme


def test_translations_are_complete():
    def keys(value, path=""):
        if isinstance(value, dict):
            return {k for n, v in value.items() for k in keys(v, f"{path}.{n}")}
        return {path}

    strings = json.loads((CODE / "strings.json").read_text())
    for file in (CODE / "translations").glob("*.json"):
        assert keys(json.loads(file.read_text())) == keys(strings), file.name
