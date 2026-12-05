"""Read-only EasyEDA Pro Direct Bridge inspection example (zero external dependencies).

Requires:
    1. `node hardware/easyeda/direct-bridge/noah_eda_daemon.mjs` running on 127.0.0.1:27189
    2. `noah-direct-control.eext` imported & connected in EasyEDA Pro
"""

from __future__ import annotations

import json
import sys
import urllib.error
import urllib.request

BASE_URL = "http://127.0.0.1:27189"


def http_get(path: str) -> dict:
    with urllib.request.urlopen(f"{BASE_URL}{path}", timeout=5) as resp:
        return json.loads(resp.read().decode("utf-8"))


def rpc(cmd: str, args: dict | None = None, timeout: int = 30) -> dict:
    payload = json.dumps({"cmd": cmd, "args": args or {}}).encode("utf-8")
    req = urllib.request.Request(
        f"{BASE_URL}/rpc",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main() -> int:
    try:
        status = http_get("/status")
    except (urllib.error.URLError, TimeoutError) as exc:
        print(
            "[ERROR] Cannot reach Direct Bridge daemon at http://127.0.0.1:27189.\n"
            "  Start it first: node hardware/easyeda/direct-bridge/noah_eda_daemon.mjs\n"
            f"  Detail: {exc}",
            file=sys.stderr,
        )
        return 1

    print(f"Daemon status: {json.dumps(status, ensure_ascii=False)}")
    if not status.get("extensionConnected"):
        print(
            "[ERROR] Daemon is running, but EasyEDA Pro extension is not connected.\n"
            "  In EasyEDA Pro: Advanced -> Extensions Manager -> Import noah-direct-control.eext\n"
            "  Check 'Allow External Interaction', then click 'Noah Direct -> 3. Connect Local Daemon (27189)'.",
            file=sys.stderr,
        )
        return 1

    doc_resp = rpc(
        "call_api",
        {"module": "dmt_SelectControl", "method": "getCurrentDocumentInfo", "params": []},
    )
    doc = doc_resp.get("result") or {}
    doc_type = doc.get("documentType")
    doc_title = doc.get("title") or doc.get("name") or "<untitled>"
    print(f"Active document: title={doc_title!r}, documentType={doc_type}")

    if doc_type != 3:
        print("Active tab is not a PCB (documentType !== 3). Switch to a PCB tab for component/DRC inspection.")
        return 0

    comp_resp = rpc("get_components_slim")
    components = comp_resp.get("result") or []
    designators = [c.get("designator") for c in components[:10] if isinstance(c, dict)]
    print(f"PCB components: {len(components)} total; first 10={designators}")

    drc_resp = rpc("drc_check", {"strict": False, "ui": False}, timeout=120)
    drc_result = drc_resp.get("result")
    if isinstance(drc_result, list):
        print(f"DRC check: {len(drc_result)} violation(s)")
    else:
        print(f"DRC check result: {json.dumps(drc_result, ensure_ascii=False)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
