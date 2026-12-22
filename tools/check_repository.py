#!/usr/bin/env python3
"""Global repository governance checks. Read-only, standard library only.

Checks active Markdown links, design inventory coverage, package manifest,
raw gzip manifest, root payload hygiene, top-level docs not pinned in the
legacy package manifest, required entry files, and tracked cache files.
"""
import gzip
import hashlib
import json
import base64
import os
import unicodedata
from urllib.parse import unquote
from urllib.request import Request, urlopen
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENTRY = ["README.md", "CHARTER.md", "AGENTS.md", "CURRENT.md", "PROJECT_MAP.md", "GOVERNANCE.md", "LICENSE", "NOTICE"]
ACTIVE_DOCS = [
    "README.md", "AGENTS.md", "CHARTER.md", "CURRENT.md", "GOVERNANCE.md",
    "engineering/README.md", "science/README.md", "bases/README.md",
    "decisions/README.md", "tools/README.md", "artifacts/README.md", "tools/schemas/README.md", "PROJECT_MAP.md",
]
LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")


def sha256_file(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def markdown_anchors(path):
    """GitHub-style ATX headings and explicit HTML anchors outside fenced code."""
    ids, counts = set(), {}
    fence = None
    for line in path.read_text(errors="ignore").splitlines():
        mark = re.match(r"^\s*([~\x60]{3,})", line)
        if mark:
            char = mark.group(1)[0]
            if fence is None:
                fence = char
            elif fence == char:
                fence = None
            continue
        if fence is not None:
            continue
        ids.update(re.findall(r'<(?:a|span)\b[^>]*(?:id|name)=["\x27]([^"\x27]+)["\x27]', line))
        heading = re.match(r"^\s{0,3}#{1,6}\s+(.+?)\s*#*\s*$", line)
        if heading:
            value = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", heading.group(1)).lower()
            slug = "".join(ch for ch in value if ch in "-_ " or unicodedata.category(ch)[0] in "LMN").replace(" ", "-")
            index = counts.get(slug, 0)
            candidate = slug if not index else f"{slug}-{index}"
            while candidate in ids:
                index += 1
                candidate = f"{slug}-{index}"
            counts[slug] = index + 1
            ids.add(candidate)
    return ids


def check_anchor(path, anchor, label, errors):
    if anchor and path.suffix.lower() == ".md" and unquote(anchor) not in markdown_anchors(path):
        errors.append(f"{label}: missing Markdown anchor: {anchor}")


def check_links(rel_paths):
    errors = []
    for rel in rel_paths:
        p = ROOT / rel
        if not p.exists():
            errors.append(f"missing active document: {rel}")
            continue
        text = p.read_text(errors="ignore")
        for m in LINK_RE.finditer(text):
            parts = m.group(1).strip().split()
            if not parts:
                errors.append(f"empty link: {rel}")
                continue
            target = parts[0].strip("<>")
            if target.startswith(("http://", "https://", "mailto:", "data:")):
                continue
            target, _, anchor = target.partition("#")
            resolved = (p.parent / target).resolve() if target else p.resolve()
            if not resolved.is_relative_to(ROOT.resolve()):
                errors.append(f"link escapes repository: {rel} -> {target}")
            elif not resolved.exists():
                errors.append(f"broken link: {rel} -> {target}")
            else:
                check_anchor(resolved, anchor, rel, errors)
    return errors


def check_entry_and_links():
    errors = [f"missing entry: {p}" for p in ENTRY if not (ROOT / p).exists()]
    docs = ACTIVE_DOCS + [str(p.relative_to(ROOT)) for p in sorted((ROOT / "design").rglob("*.md"))]
    errors += check_links(docs)
    readme = (ROOT / "README.md").read_text() if (ROOT / "README.md").exists() else ""
    agents = (ROOT / "AGENTS.md").read_text() if (ROOT / "AGENTS.md").exists() else ""
    if "GOVERNANCE.md" not in readme:
        errors.append("README.md does not link GOVERNANCE.md")
    if "GOVERNANCE.md" not in agents:
        errors.append("AGENTS.md does not reference GOVERNANCE.md")
    return errors


def check_design_inventory():
    inv = ROOT / "design/D08_DESIGN_INVENTORY.md"
    if not inv.exists():
        return ["missing design/D08_DESIGN_INVENTORY.md"]
    text = inv.read_text()
    listed = set(re.findall(r"\]\(([^)]+)\)", text))
    actual = {str(p.relative_to(ROOT / "design")) for p in (ROOT / "design").rglob("*") if p.is_file()}
    errors = []
    missing = sorted(actual - listed)
    extra = sorted(listed - actual)
    if missing:
        errors.append("design inventory missing: " + ", ".join(missing))
    if extra:
        errors.append("design inventory extra: " + ", ".join(extra))
    return errors


def check_package_manifest():
    base = ROOT / "artifacts/D09_M5_ORIGIN128/root_payload"
    manifest = base / "SHA256SUMS"
    if not manifest.exists():
        return ["missing artifacts/D09_M5_ORIGIN128/root_payload/SHA256SUMS"]
    errors = []
    for line in manifest.read_text().splitlines():
        if not line.strip():
            continue
        m = re.match(r"^([0-9a-f]{64})  (.+)$", line)
        if not m:
            errors.append("bad root_payload/SHA256SUMS row")
            continue
        expected, rel = m.groups()
        p = base / rel
        if not p.resolve().is_relative_to(base.resolve()):
            errors.append(f"root_payload manifest path escapes payload: {rel}")
            continue
        if not p.is_file():
            errors.append(f"root_payload/SHA256SUMS missing: {rel}")
        elif sha256_file(p) != expected:
            errors.append(f"root_payload/SHA256SUMS mismatch: {rel}")
    return errors


def check_raw_gzip_manifest():
    base = ROOT / "design/version_edges"
    manifest = base / "SHA256SUMS"
    errors = []
    for line in manifest.read_text().splitlines():
        if not line.strip():
            continue
        expected, name = line.split("  ", 1)
        p = base / name
        if not p.exists():
            gz = base / (name + ".gz")
            if not gz.exists():
                errors.append(f"version_edges manifest missing: {name}")
                continue
            actual = hashlib.sha256(gzip.decompress(gz.read_bytes())).hexdigest()
        else:
            actual = sha256_file(p)
        if actual != expected:
            errors.append(f"version_edges hash mismatch: {name}")
    return errors


def check_tracked_caches():
    try:
        out = subprocess.check_output(["git", "-C", str(ROOT), "ls-files"], text=True)
    except Exception as e:
        return [f"git ls-files failed: {e}"]
    bad = [f for f in out.splitlines() if "__pycache__/" in f or f.endswith((".pyc", ".pyo"))]
    return ["tracked cache file: " + f for f in bad]


def check_root_hygiene():
    forbidden = [
        "run", "shards", "audit", "continuation", "observation_shards",
        "operations.jsonl", "prepared.json", "prefix_directories.json",
        "prefix_inventory.json", "prefix_ledger.db", "summary.json",
        "DIRECTORIES.json", "PROTOCOL.md", "README_M5.md", "PACKAGE_SHA256SUMS",
        "partial_source.zip", "RAW_GIT_DIRECTORIES.json", "RAW_GIT_SHA256SUMS",
        "actual_runs", "execution_logs", "bridge", "bridge-manifest.json",
    ]
    errors = []
    for name in forbidden:
        if (ROOT / name).exists():
            errors.append(f"root payload entry must be archived under artifacts/: {name}")
    for p in sorted(ROOT.glob("slice-*.json")):
        errors.append(f"root payload entry must be archived under artifacts/: {p.name}")
    return errors


ROOT_OBJECT_DOCS = ["README.md", "CHARTER.md", "AGENTS.md", "GOVERNANCE.md", "CURRENT.md", "PROJECT_MAP.md"]
ORDER = ["README.md", "CHARTER.md", "AGENTS.md", "GOVERNANCE.md", "PROJECT_MAP.md", "CURRENT.md"]
ORDER_MARKER = "<!-- ROOT_READ_ORDER: " + " > ".join(ORDER) + " -->"
ORDER_TEXT = " → ".join(p.removesuffix(".md") for p in ORDER)
CONTRACT = re.compile(
    r"^> \*\*对象契约\*\*：类型=([^；\n]+)；初衷=([^；\n]+)；职责=([^；\n]+)；边界=([^；\n]+)；"
    r"维护/验收见 \[GOVERNANCE\.md\]\(GOVERNANCE\.md#root-object-contract\)。$"
)
STATES = {"OPEN", "IN_PROGRESS", "BLOCKED", "ACCEPTED_LIMITED", "ACCEPTED", "REJECTED", "NOT_REACHED"}
ID = re.compile(r"[A-Z][A-Za-z0-9-]*")
PIN = re.compile(r"https://github\.com/www51cy/chatgpt_asm/(?:blob|tree)/([0-9a-f]{40})(?:/[^#\s]+)?(?:#[^\s]+)?$")
NODE_COLUMNS = ["ID", "初衷", "输入/继承", "结果与边界/退出原因", "状态", "证据等级", "证据"]
EDGE_COLUMNS = ["父", "子", "类型", "触发/传递物", "证据"]


def nonempty(value):
    return bool(value.strip()) and value.strip() not in {"…", "...", "-", "?", "TODO", "TBD"}


def table_rows(lines, columns, label, errors):
    rows = []
    for line in lines:
        if not line.strip():
            continue
        if not line.startswith("|") or not line.endswith("|"):
            errors.append(f"{label}: non-table line")
            continue
        row = [v.strip() for v in line[1:-1].split("|")]
        if len(row) != len(columns) or not all(nonempty(v) for v in row):
            errors.append(f"{label}: invalid fields: {line[:100]}")
            continue
        rows.append(row)
    if len(rows) < 2 or rows[0] != columns or rows[1] != ["---"] * len(columns):
        errors.append(f"{label}: missing/conflicting table header")
        return []
    return rows[2:]


def marked_table(doc, name, columns, errors):
    begin, end = f"<!-- MAP_{name}_BEGIN -->", f"<!-- MAP_{name}_END -->"
    if doc.count(begin) != 1 or doc.count(end) != 1 or doc.index(begin) >= doc.index(end):
        errors.append(f"MAP_{name}: marker count/order")
        return []
    return table_rows(doc.split(begin, 1)[1].split(end, 1)[0].splitlines(), columns, name, errors)


def evidence(value, label, errors):
    matches = list(LINK_RE.finditer(value))
    if not matches:
        errors.append(f"{label}: missing evidence link")
    for m in matches:
        url = m.group(1).strip()
        if url.startswith("https://github.com/www51cy/chatgpt_asm/"):
            if not PIN.fullmatch(url):
                errors.append(f"{label}: evidence link requires full commit pin: {url}")
        elif not url or url.startswith(("#", "/", "\\", "http:", "https:", "data:", "mailto:")):
            errors.append(f"{label}: evidence must be repository path or pinned GitHub object")
        elif not (ROOT / url.split("#", 1)[0]).resolve().is_relative_to(ROOT.resolve()):
            errors.append(f"{label}: evidence path escapes repository")
        elif not (ROOT / url.split("#", 1)[0]).is_file():
            errors.append(f"{label}: evidence target missing: {url}")
        else:
            target, _, anchor = url.partition("#")
            check_anchor(ROOT / target, anchor, label, errors)


def check_map(doc, cur, errors):
    metas = re.findall(r"^<!-- MAP_META: (.*?) -->$", doc, re.M)
    if len(metas) != 1 or doc.count("<!-- MAP_META:") != 1 or not re.fullmatch(
        r"version=[0-9]+\.[0-9]+; status=(?:DRAFT|ACCEPTED); owner=A; snapshot=[0-9a-f]{40}", metas[0] if metas else ""
    ):
        errors.append("MAP_META: invalid or duplicate metadata")
    else:
        version, status = re.match(r"version=([0-9]+\.[0-9]+); status=(DRAFT|ACCEPTED);", metas[0]).groups()
        title = doc.splitlines()[0]
        expected = ("审阅草稿" if status == "DRAFT" else "已审阅") + " v" + version
        if not re.fullmatch(r"# ASM 项目科研推演网络（PROJECT_MAP · " + re.escape(expected) + r"）", title):
            errors.append("MAP_META title/version/status mismatch")
        if status == "ACCEPTED":
            for name in ("MAP_ACCEPTANCE_A", "MAP_ACCEPTANCE_D", "MAP_ACCEPTANCE_HANDOFF"):
                links = re.findall(rf"^<!-- {name}: (.+) -->$", doc, re.M)
                if len(links) != 1:
                    errors.append(f"MAP ACCEPTED missing/duplicate {name}")
                else:
                    evidence(links[0], name, errors)
    nodes = {}
    for row in marked_table(doc, "NODES", NODE_COLUMNS, errors):
        key, purpose, source, outcome, status, grade, link = row
        if not ID.fullmatch(key) or key in nodes:
            errors.append(f"MAP node invalid/duplicate ID: {key}")
        nodes[key] = status
        if status not in STATES or grade not in {"DOCUMENTED", "REPORTED"}:
            errors.append(f"MAP node status/grade invalid: {key}")
        evidence(link, f"MAP node {key}", errors)
    gaps = set()
    for key, missing, remedy in marked_table(doc, "GAPS", ["ID", "哪条边未完全确认", "缺什么 / 如何消除不确定性"], errors):
        if not re.fullmatch(r"GAP-[0-9]+", key) or key in gaps:
            errors.append(f"MAP invalid/duplicate GAP: {key}")
        gaps.add(key)
    references = set(re.findall(r"GAP-[0-9]+", doc))
    if not references.issubset(gaps):
        errors.append("MAP unknown GAP references: " + ", ".join(sorted(references - gaps)))
    if "ROOT" not in nodes:
        errors.append("MAP ROOT missing")
    graph = {n: set() for n in nodes}
    seen = set()
    for a, b, kind, transfer, link in marked_table(doc, "EDGES", EDGE_COLUMNS, errors):
        label = f"MAP edge {a}->{b}"
        if (a, b, kind) in seen:
            errors.append(f"{label}: duplicate")
        seen.add((a, b, kind))
        if kind not in {"E", "D", "I", "N"}:
            errors.append(f"{label}: illegal edge type")
        if a not in nodes or b not in nodes or a == b or b == "ROOT":
            errors.append(f"{label}: invalid parent/child")
        else:
            graph[a].add(b)
        if kind == "N" and not re.fullmatch(r"physics=[^;]+; root=[^;]+; interval=[^;]+", transfer):
            errors.append(f"{label}: N requires physics, root and interval identity")
        evidence(link, label, errors)
    # Check acyclicity and ROOT reachability independently.
    indegree = dict.fromkeys(graph, 0)
    for children in graph.values():
        for child in children:
            indegree[child] += 1
    queue = [n for n, degree in indegree.items() if not degree]
    processed = []
    while queue:
        node = queue.pop()
        processed.append(node)
        for child in graph[node]:
            indegree[child] -= 1
            if not indegree[child]:
                queue.append(child)
    if len(processed) != len(graph):
        errors.append("MAP graph contains cycle")
    reachable, pending = set(), ["ROOT"] if "ROOT" in graph else []
    while pending:
        node = pending.pop()
        if node not in reachable:
            reachable.add(node)
            pending.extend(graph[node])
    if reachable != set(nodes):
        errors.append("MAP unreachable nodes: " + ", ".join(sorted(set(nodes) - reachable)))
    marker = "<!-- CURRENT_STATE_BEGIN -->"
    frontier = re.findall(r"^<!-- CURRENT_MAP_NODE: ([A-Z][A-Za-z0-9-]*) -->$", cur, re.M)
    if (cur.count(marker) != 1 or cur.count("<!-- CURRENT_MAP_NODE:") != 1
            or len(frontier) != 1 or marker + "\n<!-- CURRENT_MAP_NODE: " + (frontier[0] if frontier else "") + " -->" not in cur
            or "> **写入规则**" not in cur.split(marker)[0]):
        errors.append("CURRENT marker count/order invalid")
    active = [n for n, status in nodes.items() if status == "IN_PROGRESS"]
    if len(active) != 1 or frontier != active:
        errors.append("CURRENT and MAP frontier mismatch")


def check_root_object_contracts():
    errors = []
    docs = {}
    for name in ROOT_OBJECT_DOCS:
        path = ROOT / name
        if not path.is_file():
            errors.append(f"missing root object document: {name}")
            continue
        doc = docs[name] = path.read_text()
        first = [line for line in doc.splitlines() if line.strip()][:2]
        match = CONTRACT.fullmatch(first[1]) if len(first) == 2 and first[0].startswith("# ") else None
        # GOVERNANCE includes one literal example in a fenced block.
        actual = [line for line in doc.splitlines() if line.startswith("> **对象契约**：") and "类型=…" not in line]
        if not match or not all(nonempty(v) for v in match.groups()) or len(actual) != 1:
            errors.append(f"invalid root object contract: {name}")
    if len(docs) != len(ROOT_OBJECT_DOCS):
        return errors
    gov = docs["GOVERNANCE.md"]
    if gov.count('<a id="root-object-contract"></a>') != 1 or '## 0. 根对象契约' not in gov or '## 0.1 阅读顺序' not in gov:
        errors.append("GOVERNANCE missing contract section/anchor")
    section = gov.split("## 0. 根对象契约", 1)[-1].split("## 0.1 阅读顺序", 1)[0]
    rows = [line for line in section.splitlines() if line.startswith("|")]
    parsed = table_rows(rows, ["对象", "初衷", "主责", "边界（不负责）", "维护条件", "验收"], "GOVERNANCE", errors)
    for name in ROOT_OBJECT_DOCS + ["decisions/"]:
        if sum(row[0] == f"\x60{name}\x60" for row in parsed) != 1:
            errors.append(f"GOVERNANCE missing/duplicate root contract row: {name}")
    if len(parsed) != len(ROOT_OBJECT_DOCS) + 2:
        errors.append("GOVERNANCE unexpected contract rows")
    if sum(row[0].startswith("任务 ") for row in parsed) != 1:
        errors.append("GOVERNANCE missing/duplicate HANDOFF contract")
    for name in ("README.md", "AGENTS.md", "GOVERNANCE.md"):
        doc = docs[name]
        # Normalize Markdown links to readable filename, then compare prose as well as marker.
        plain = LINK_RE.sub(lambda m: m.group(1).split("#")[0], doc).replace(".md", "")
        if doc.count("<!-- ROOT_READ_ORDER:") != 1 or ORDER_MARKER not in doc or ORDER_TEXT not in plain:
            errors.append(f"root reading order mismatch: {name}")
    check_map(docs["PROJECT_MAP.md"], docs["CURRENT.md"], errors)
    for name, doc in docs.items():
        for match in LINK_RE.finditer(doc):
            target = match.group(1).strip()
            if "#" in target and not target.startswith(("http:", "https:", "mailto:", "data:")):
                path, _, anchor = target.partition("#")
                resolved = ((ROOT / name).parent / path).resolve() if path else ROOT / name
                if resolved.is_file() and resolved.is_relative_to(ROOT.resolve()):
                    check_anchor(resolved, anchor, name, errors)
    return errors



def git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *args], text=True, capture_output=True)


def remote_json(path):
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        raise ValueError("local Git object missing; provide read-only GITHUB_TOKEN or fetch history")
    request = Request("https://api.github.com/repos/www51cy/chatgpt_asm/" + path,
                      headers={"Authorization": "Bearer " + token, "Accept": "application/vnd.github+json",
                               "User-Agent": "asm-governance-check"})
    with urlopen(request, timeout=15) as response:
        return json.load(response)


def check_pin(sha, shallow):
    if git("cat-file", "-e", sha + "^{commit}").returncode == 0:
        return True
    if not shallow:
        return False
    try:
        return remote_json("git/commits/" + sha).get("sha") == sha
    except (OSError, ValueError):
        return False


def gap_ids(doc):
    return set(re.findall(r"^\|\s*(GAP-[0-9]+)\s*\|", doc, re.M))


def gap_continuity(old, new):
    missing = gap_ids(old) - gap_ids(new)
    return ["MAP previous GAP removed: " + ", ".join(sorted(missing))] if missing else []


def check_map_provenance():
    """Check immutable commit pins and historical GAP identity, independently of syntax."""
    path = ROOT / "PROJECT_MAP.md"
    if not path.is_file():
        return ["missing PROJECT_MAP.md"]
    doc = path.read_text()
    snapshots = re.findall(r"^<!-- MAP_META: .*snapshot=([0-9a-f]{40}) -->$", doc, re.M)
    if len(snapshots) != 1:
        return ["MAP snapshot missing/invalid"]
    probe = git("rev-parse", "--is-shallow-repository")
    if probe.returncode:
        return ["MAP provenance requires a Git checkout"]
    shallow = probe.stdout.strip() == "true"
    pins = {snapshots[0]}
    errors = []
    for link in LINK_RE.finditer(doc):
        value = link.group(1).strip()
        if value.startswith("https://github.com/www51cy/chatgpt_asm/"):
            match = PIN.fullmatch(value)
            if match:
                pins.add(match.group(1))
            else:
                errors.append(f"MAP unpinned repository link: {value}")
    # Collect fixed commit pins from every root object document before verifying existence.
    for doc_name in ROOT_OBJECT_DOCS:
        doc_path = ROOT / doc_name
        if not doc_path.is_file():
            continue
        for link in LINK_RE.finditer(doc_path.read_text(errors="ignore")):
            match = PIN.fullmatch(link.group(1).strip())
            if match:
                pins.add(match.group(1))
    errors.extend(f"MAP commit missing/unverified: {sha}" for sha in sorted(pins) if not check_pin(sha, shallow))
    if not shallow and git("merge-base", "--is-ancestor", snapshots[0], "HEAD").returncode:
        errors.append("MAP snapshot is not an ancestor of HEAD")
    # Compare with immutable map baseline, every local historical map version, and PR/push predecessor.
    bases = {snapshots[0]}
    if not shallow:
        for ref in ("HEAD", "HEAD^"):
            probe_ref = git("rev-parse", "--verify", ref)
            if probe_ref.returncode == 0 and re.fullmatch(r"[0-9a-f]{40}", probe_ref.stdout.strip()):
                bases.add(probe_ref.stdout.strip())
        history = git("rev-list", "--full-history", "HEAD", "--", "PROJECT_MAP.md")
        if history.returncode == 0:
            bases.update(sha for sha in history.stdout.split() if re.fullmatch(r"[0-9a-f]{40}", sha))
    if (base := os.environ.get("ASM_MAP_BASE_SHA")) and base != "0" * 40:
        if re.fullmatch(r"[0-9a-f]{40}", base):
            bases.add(base)
        else:
            errors.append("invalid ASM_MAP_BASE_SHA")
    for base in sorted(bases):
        obj = git("show", base + ":PROJECT_MAP.md")
        if obj.returncode == 0:
            prior = obj.stdout
        elif shallow:
            try:
                data = remote_json("contents/PROJECT_MAP.md?ref=" + base)
                prior = base64.b64decode(data["content"]).decode("utf-8")
            except (OSError, ValueError, KeyError):
                errors.append(f"MAP prior GAP baseline unavailable: {base}")
                continue
        else:
            # A baseline predating this file legitimately contains no GAP IDs.
            if check_pin(base, False):
                continue
            errors.append(f"MAP previous commit missing: {base}")
            continue
        errors.extend(gap_continuity(prior, doc))
    return errors


def check_payload_manifest_scope():
    base = ROOT / "artifacts/D09_M5_ORIGIN128/root_payload"
    manifest = base / "SHA256SUMS"
    if not manifest.exists():
        return []
    errors = []
    for line in manifest.read_text().splitlines():
        if "  " not in line:
            continue
        rel = line.split("  ", 1)[1]
        if rel.startswith(("../", "/")) or rel.startswith(("design/", "engineering/", "bases/", "science/", "artifacts/")):
            errors.append(f"root_payload manifest must be payload-local, not repo-relative: {rel}")
    return errors

def check_dead_workflow_references():
    errors = []
    patterns = (
        "engineering/e1-e2-u1-matrix-contract",
        "i08-",
        "tools/github-bridge-artifact-probe-v3",
    )
    wd = ROOT / ".github/workflows"
    if not wd.exists():
        return []
    for p in sorted(wd.glob("*")):
        if not p.is_file():
            continue
        text = p.read_text(errors="ignore")
        for pat in patterns:
            if pat in text:
                errors.append(f"archived/dead branch reference in workflow {p.name}: {pat}")
    return errors


def check_schemas():
    errors = []
    for name in ("run_manifest.schema.json", "status.schema.json"):
        p = ROOT / "tools/schemas" / name
        if not p.exists():
            errors.append(f"missing schema: {name}")
            continue
        try:
            d = json.loads(p.read_text())
        except Exception as e:
            errors.append(f"invalid schema JSON {name}: {e}")
            continue
        if "$schema" not in d or d.get("type") != "object" or not isinstance(d.get("required"), list):
            errors.append(f"schema lacks minimal structure: {name}")
    return errors


def main():
    checks = {
        "entry_and_links": check_entry_and_links(),
        "design_inventory": check_design_inventory(),
        "package_manifest": check_package_manifest(),
        "raw_gzip_manifest": check_raw_gzip_manifest(),
        "tracked_caches": check_tracked_caches(),
        "root_hygiene": check_root_hygiene(),
        "payload_manifest_scope": check_payload_manifest_scope(),
        "dead_workflow_references": check_dead_workflow_references(),
        "schemas": check_schemas(),
        "root_object_contracts": check_root_object_contracts(),
        "map_provenance": check_map_provenance(),
    }
    errors = [e for errs in checks.values() for e in errs]
    print("repository governance checks:")
    for name, errs in checks.items():
        print(f"  {name}: {'PASS' if not errs else 'FAIL'}")
    if errors:
        for e in errors[:100]:
            print("ERROR:", e)
        print(f"FAILED: {len(errors)} error(s)")
        return 1
    print("PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
