#!/usr/bin/env python3
"""Compare the versions the setup guide states (data/versions.json) with their upstream sources.

Prints a Markdown report. In GitHub Actions it also writes drift=true|false to $GITHUB_OUTPUT.
Standard library only. Run it from anywhere: python3 scripts/check_versions.py
"""
import json
import os
import re
import sys
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = "https://raw.githubusercontent.com"
SOURCES = {
    "matrix": f"{RAW}/midnightntwrk/midnight-docs/main/docs/relnotes/support-matrix.json",
    "toolchain": f"{RAW}/midnightntwrk/midnight-examples/main/toolchain.json",
    "examples_pkg": f"{RAW}/midnightntwrk/midnight-examples/main/package.json",
    "mnkit": "https://registry.npmjs.org/-/package/mnkit/dist-tags",
    "midskills": "https://registry.npmjs.org/midskills-mcp",
    "releases": "https://api.github.com/repos/LFDT-Minokawa/compact/releases?per_page=15",
}
TEMPLATES = [
    "plugins/compact-cli-dev/skills/core/templates/cli/package.json.tmpl",
    "plugins/midnight-dapp-dev/skills/core/templates/api/package.json",
]
MATRIX_KEYS = {
    "Compact toolchain": "compiler",
    "Compact runtime": "compactRuntime",
    "Midnight.js": "midnightJs",
    "Wallet SDK": "walletSdk",
    "Proof server": "proofServer",
    "DApp Connector API": "dappConnectorApi",
}

rows = []      # (item, page, upstream, status, source)
notes = []
drift = False


def fetch(url):
    headers = {"User-Agent": "midnight-builder-resources-version-check"}
    token = os.environ.get("GITHUB_TOKEN")
    if token and url.startswith("https://api.github.com"):
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, r.read().decode("utf-8")
    except urllib.error.HTTPError as e:
        return e.code, ""


def fetch_json(url):
    status, body = fetch(url)
    if status != 200:
        raise RuntimeError(f"HTTP {status} from {url}")
    return json.loads(body)


def compare(item, page, upstream, source):
    global drift
    same = str(page) == str(upstream)
    if not same:
        drift = True
    rows.append((item, page, upstream, "ok" if same else "**changed**", source))


def failed(item, source, err):
    global drift
    drift = True
    rows.append((item, "?", f"could not check ({err})", "**check by hand**", source))


def main():
    global drift
    pins = json.load(open(os.path.join(ROOT, "data", "versions.json"), encoding="utf-8"))
    page = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
    sm = pins["supportMatrix"]

    # 1. Support matrix: the versions the guide pins.
    try:
        matrix = fetch_json(SOURCES["matrix"])
        by_name = {c["component"]: c for c in matrix["components"]}
        for comp, key in MATRIX_KEYS.items():
            c = by_name.get(comp)
            if not c:
                failed(f"Matrix: {comp}", SOURCES["matrix"], "component missing")
                continue
            per_net = {n: v.get("version") for n, v in c["versions"].items()}
            if len(set(per_net.values())) > 1:
                notes.append(f"The matrix lists different {comp} versions per network: {per_net}. The guide follows Preprod and Mainnet.")
            compare(f"Matrix: {comp}", sm[key], per_net.get("preprod"), SOURCES["matrix"])
        lang = re.search(r"Language version (\d+\.\d+)", by_name["Compact toolchain"]["versions"]["preprod"].get("notes", ""))
        compare("Matrix: Compact language", sm["language"], lang.group(1) if lang else "not stated", SOURCES["matrix"])
    except Exception as e:  # noqa: BLE001
        failed("Support matrix", SOURCES["matrix"], e)

    # 2. Official examples.
    try:
        tc = fetch_json(SOURCES["toolchain"])
        compare("Examples: compiler", pins["examples"]["compiler"], tc["compact"]["compiler"], SOURCES["toolchain"])
        compare("Examples: language", pins["examples"]["language"], tc["compact"]["language"], SOURCES["toolchain"])
        pkg = fetch_json(SOURCES["examples_pkg"])
        npm_req = pkg.get("devEngines", {}).get("packageManager", {}).get("version", "")
        m = re.search(r"(\d+\.\d+)", npm_req)
        compare("Examples: minimum npm", pins["examples"]["npmMin"], m.group(1) if m else npm_req or "not stated", SOURCES["examples_pkg"])
    except Exception as e:  # noqa: BLE001
        failed("midnight-examples", SOURCES["toolchain"], e)

    # 3. mnkit (the guide says to wait for a full release).
    try:
        tags = fetch_json(SOURCES["mnkit"])
        compare("mnkit: npm latest", pins["mnkit"]["latest"], tags.get("latest"), SOURCES["mnkit"])
        compare("mnkit: npm next", pins["mnkit"]["next"], tags.get("next"), SOURCES["mnkit"])
    except Exception as e:  # noqa: BLE001
        failed("mnkit", SOURCES["mnkit"], e)

    # 4. midnight-expert project templates (watch-out bullet).
    found = set()
    for path in TEMPLATES:
        url = f"{RAW}/midnightntwrk/midnight-expert/main/{path}"
        status, body = fetch(url)
        if status != 200:
            failed("midnight-expert template", url, f"HTTP {status}")
            continue
        found.update(re.findall(r'"@midnight-?ntwrk/midnight-js-contracts"\s*:\s*"\^?~?([0-9][^"]*)"', body))
    if found:
        compare("midnight-expert templates: Midnight.js", pins["midnightExpertTemplates"]["midnightJs"], ", ".join(sorted(found)),
                "midnightntwrk/midnight-expert templates")

    # 5. midskills-mcp (the guide says it is not on npm).
    status, _ = fetch(SOURCES["midskills"])
    if status in (200, 404):
        compare("midskills-mcp published on npm", pins["midskillsMcpOnNpm"], status == 200, SOURCES["midskills"])
    else:
        failed("midskills-mcp", SOURCES["midskills"], f"HTTP {status}")

    # 6. Newest compiler release (information only: the guide follows the matrix).
    try:
        rel = fetch_json(SOURCES["releases"])
        stable = [r["tag_name"] for r in rel if not r.get("prerelease") and r["tag_name"].startswith("compactc-v")]
        if stable:
            newest = stable[0].removeprefix("compactc-v")
            if newest != sm["compiler"]:
                notes.append(f"Newest compiler release is {newest}, the guide pins {sm['compiler']}. Follow the support matrix, not the newest release.")
    except Exception as e:  # noqa: BLE001
        notes.append(f"Could not read compiler releases: {e}")

    # 7. The page must agree with versions.json.
    for needle in (f"compact update {sm['compiler']}", f"proof-server:{sm['proofServer']}", f"Midnight.js {sm['midnightJs']}",
                   f"language {sm['language']}", f"npm {pins['examples']['npmMin']}", pins["mnkit"]["next"]):
        if needle not in page:
            drift = True
            rows.append((f"index.html mentions `{needle}`", "expected", "missing", "**page out of step**", "index.html"))

    print(f"## Version check (guide last checked {pins['checked']})\n")
    print("| Item | Guide says | Upstream now | Status | Source |")
    print("|---|---|---|---|---|")
    for r in rows:
        print("| " + " | ".join(str(x) for x in r) + " |")
    if notes:
        print("\n**Notes**\n")
        for n in notes:
            print(f"- {n}")
    print("\n" + ("Something changed: update the guide, `data/versions.json` and the dates in the same pull request. See MAINTAINING.md."
                  if drift else "Everything matches."))

    out = os.environ.get("GITHUB_OUTPUT")
    if out:
        with open(out, "a", encoding="utf-8") as f:
            f.write(f"drift={'true' if drift else 'false'}\n")


if __name__ == "__main__":
    sys.exit(main())
