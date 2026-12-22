#!/usr/bin/env python3
"""Global repository governance checks. Read-only, standard library only.

Checks active Markdown links, design inventory coverage, package manifest,
raw gzip manifest, root payload hygiene, top-level docs not pinned in the
legacy package manifest, required entry files, and tracked cache files.
"""
import gzip
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENTRY = ["README.md", "CHARTER.md", "AGENTS.md", "CURRENT.md", "GOVERNANCE.md", "LICENSE", "NOTICE"]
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


def check_links(rel_paths):
    errors = []
    for rel in rel_paths:
        p = ROOT / rel
        if not p.exists():
            errors.append(f"missing active document: {rel}")
            continue
        text = p.read_text(errors="ignore")
        for m in LINK_RE.finditer(text):
            target = m.group(1).strip().split()[0].strip("<>")
            if target.startswith(("http://", "https://", "mailto:", "#", "data:")):
                continue
            target = target.split("#", 1)[0]
            if not target:
                continue
            if not (p.parent / target).resolve().exists():
                errors.append(f"broken link: {rel} -> {target}")
    return errors


def check_entry_and_links():
    errors = [f"missing entry: {p}" for p in ENTRY if not (ROOT / p).exists()]
    docs = ACTIVE_DOCS + [str(p.relative_to(ROOT)) for p in sorted((ROOT / "design").rglob("*.md"))]
    errors += check_links(docs)
    readme = (ROOT / "README.md").read_text()
    agents = (ROOT / "AGENTS.md").read_text()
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


def check_root_object_contracts():
    errors = []
    gov = (ROOT / "GOVERNANCE.md").read_text(errors="ignore")
    if "## 0. 根对象契约" not in gov:
        errors.append("GOVERNANCE.md missing root object contract section")
    for term in ("初衷", "职责", "边界", "维护", "验收"):
        if term not in gov:
            errors.append(f"GOVERNANCE.md root object contract missing term: {term}")
    for name in ROOT_OBJECT_DOCS:
        p = ROOT / name
        if not p.exists():
            errors.append(f"missing root object document: {name}")
            continue
        head = p.read_text(errors="ignore")[:4000]
        if "> **对象契约**：类型=" not in head:
            errors.append(f"missing object contract header: {name}")
        if "GOVERNANCE.md" not in head:
            errors.append(f"object contract does not link GOVERNANCE.md: {name}")
    cur = (ROOT / "CURRENT.md").read_text(errors="ignore")
    if "<!-- CURRENT_STATE_BEGIN -->" not in cur:
        errors.append("CURRENT.md missing CURRENT_STATE_BEGIN marker")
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
