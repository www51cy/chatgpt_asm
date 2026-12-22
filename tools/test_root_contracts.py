#!/usr/bin/env python3
"""Positive baseline and fail-closed governance mutations; no machine runs."""
import tempfile
import os
import subprocess
from unittest.mock import patch
import unittest
from pathlib import Path
import check_repository as check


class ContractTests(unittest.TestCase):
    def test_positive(self):
        self.assertEqual(check.check_root_object_contracts(), [])

    def test_provenance_and_gap_continuity(self):
        root = check.ROOT
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {"ASM_MAP_BASE_SHA": "", "GITHUB_TOKEN": ""}):
            try:
                check.ROOT = Path(tmp)
                def git(*args):
                    return subprocess.check_output(["git", "-C", tmp, *args], text=True, stderr=subprocess.DEVNULL).strip()
                git("init")
                git("config", "user.email", "fixture@example.invalid")
                git("config", "user.name", "fixture")
                path = check.ROOT / "PROJECT_MAP.md"
                path.write_text("| GAP-01 | original | remedy |\n| GAP-02 | original | remedy |\n")
                git("add", "PROJECT_MAP.md")
                git("commit", "-m", "baseline")
                sha = git("rev-parse", "HEAD")
                body = f"<!-- MAP_META: version=0.2; status=DRAFT; owner=A; snapshot={sha} -->\n"
                body += "| GAP-01 | original | remedy |\n| GAP-02 | original | remedy |\n"
                path.write_text(body)
                self.assertEqual(check.check_map_provenance(), [])
                self.assertTrue(check.check_pin(sha, False))
                self.assertFalse(check.check_pin("0" * 40, False))
                path.write_text(body.replace(sha, "0" * 40))
                self.assertTrue(check.check_map_provenance())
                path.write_text(body + "[偽](https://github.com/www51cy/chatgpt_asm/blob/" + "0" * 40 + "/CHARTER.md)\n")
                self.assertTrue(check.check_map_provenance())
                path.write_text(body)
                (check.ROOT / "README.md").write_text("[偽](https://github.com/www51cy/chatgpt_asm/blob/" + "0" * 40 + "/CHARTER.md)\n")
                self.assertTrue(any("MAP commit missing/unverified" in e for e in check.check_map_provenance()))
                (check.ROOT / "README.md").unlink()
                path.write_text(body.replace("| GAP-02 | original | remedy |\n", ""))
                self.assertTrue(check.check_map_provenance())
                with patch.object(check, "git") as mocked, patch.object(check, "remote_json") as remote:
                    mocked.return_value.returncode = 1
                    remote.return_value = {"sha": sha}
                    self.assertTrue(check.check_pin(sha, True))
                    self.assertFalse(check.check_pin("0" * 40, True))
                anchor = check.ROOT / "anchors.md"
                anchor.write_text("# 中文 标题\n## A test!\n## A test!\n<a id=\"explicit\"></a>\n")
                self.assertTrue({"中文-标题", "a-test", "a-test-1", "explicit"}.issubset(check.markdown_anchors(anchor)))
            finally:
                check.ROOT = root

    def test_local_gap_history(self):
        root = check.ROOT
        def git(tmp, *args):
            return subprocess.check_output(["git", "-C", tmp, *args], text=True, stderr=subprocess.DEVNULL).strip()
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {"ASM_MAP_BASE_SHA": "", "GITHUB_TOKEN": ""}):
            try:
                check.ROOT = Path(tmp)
                git(tmp, "init")
                git(tmp, "config", "user.email", "fixture@example.invalid")
                git(tmp, "config", "user.name", "fixture")
                path = check.ROOT / "PROJECT_MAP.md"
                path.write_text("| GAP-01 | original | remedy |\n")
                git(tmp, "add", "PROJECT_MAP.md")
                git(tmp, "commit", "-m", "origin")
                base = git(tmp, "rev-parse", "HEAD")
                meta = f"<!-- MAP_META: version=0.2; status=DRAFT; owner=A; snapshot={base} -->\n"
                path.write_text(meta + "| GAP-01 | original | remedy |\n| GAP-02 | new | keep |\n")
                git(tmp, "add", "PROJECT_MAP.md")
                git(tmp, "commit", "-m", "add gap")
                self.assertEqual(check.check_map_provenance(), [])
                path.write_text(meta + "| GAP-01 | original | remedy |\n")
                git(tmp, "add", "PROJECT_MAP.md")
                git(tmp, "commit", "-m", "remove gap one step")
                self.assertTrue(any("GAP-02" in e for e in check.check_map_provenance()))
                path.write_text(meta + "| GAP-01 | original | remedy |\n| 注 | harmless |\n")
                git(tmp, "add", "PROJECT_MAP.md")
                git(tmp, "commit", "-m", "later unrelated map edit")
                self.assertTrue(any("GAP-02" in e for e in check.check_map_provenance()))
                with patch.dict(os.environ, {"ASM_MAP_BASE_SHA": "0" * 40}):
                    self.assertTrue(any("GAP-02" in e for e in check.check_map_provenance()))
            finally:
                check.ROOT = root

    def test_merge_side_branch_gap(self):
        root = check.ROOT
        def git(tmp, *args):
            return subprocess.check_output(["git", "-C", tmp, *args], text=True, stderr=subprocess.DEVNULL).strip()
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {"ASM_MAP_BASE_SHA": "", "GITHUB_TOKEN": ""}):
            try:
                check.ROOT = Path(tmp)
                git(tmp, "init", "-b", "main")
                git(tmp, "config", "user.email", "fixture@example.invalid")
                git(tmp, "config", "user.name", "fixture")
                path = check.ROOT / "PROJECT_MAP.md"
                path.write_text("| GAP-01 | original | remedy |\n")
                git(tmp, "add", "PROJECT_MAP.md")
                git(tmp, "commit", "-m", "origin")
                base = git(tmp, "rev-parse", "HEAD")
                meta = f"<!-- MAP_META: version=0.2; status=DRAFT; owner=A; snapshot={base} -->\n"
                git(tmp, "checkout", "-b", "side")
                path.write_text(meta + "| GAP-01 | original | remedy |\n| GAP-03 | side | keep |\n")
                git(tmp, "add", "PROJECT_MAP.md")
                git(tmp, "commit", "-m", "side adds gap")
                git(tmp, "checkout", "main")
                path.write_text(meta + "| GAP-01 | main edit | remedy |\n")
                git(tmp, "add", "PROJECT_MAP.md")
                git(tmp, "commit", "-m", "main edit")
                git(tmp, "merge", "-s", "ours", "--no-edit", "side")
                self.assertTrue(any("GAP-03" in e for e in check.check_map_provenance()))
            finally:
                check.ROOT = root

    def test_negative_controls(self):
        cases = [
            ("README.md", "初衷=让执行者认识并进入项目", "初衷="),
            ("README.md", "职责=根入口链接与阅读顺序", "职责="),
            ("README.md", "边界=不记录当前状态、科学裁决或历史流水", "边界="),
            ("README.md", "> **对象契约**", "> fake **对象契约**"),
            ("README.md", "GOVERNANCE.md#root-object-contract", "GOVERNANCE.md#bad"),
            ("README.md", "README → CHARTER → AGENTS", "README → AGENTS → CHARTER"),
            ("GOVERNANCE.md", '<a id="root-object-contract"></a>', '<a id="wrong"></a>'),
            ("GOVERNANCE.md", "| \x60PROJECT_MAP.md\x60 |", "| \x60FAKE_MAP.md\x60 |"),
            ("GOVERNANCE.md", "A 在重大节点/路线变化时更新", ""),
            ("PROJECT_MAP.md", "owner=A;", "owner=B;"),
            ("PROJECT_MAP.md", "status=DRAFT;", "status=PASS;"),
            ("PROJECT_MAP.md", "version=0.2;", "version=oops;"),
            ("PROJECT_MAP.md", "| ROOT | 固定", "| FAKE | 固定"),
            ("PROJECT_MAP.md", "| ROOT | Q1 | E |", "| MISSING | Q1 | E |"),
            ("PROJECT_MAP.md", "| ROOT | Q1 | E |", "| ROOT | Q1 | Z |"),
            ("PROJECT_MAP.md", "| ROOT | Q1 | E |", "| ROOT | Q1 | N |"),
            ("PROJECT_MAP.md", "| Q1 | 历史", "| ROOT | 历史"),
            ("PROJECT_MAP.md", "| OPEN | DOCUMENTED |", "| PASS | DOCUMENTED |"),
            ("PROJECT_MAP.md", "| OPEN | DOCUMENTED |", "| OPEN | PROVEN |"),
            ("PROJECT_MAP.md", "| ROOT | Q1 | E | 科学问题展开 | [章程](CHARTER.md) |", "| ROOT | Q1 | E | 科学问题展开 | 无链接 |"),
            ("PROJECT_MAP.md", "| ROOT | Q1 | E | 科学问题展开 | [章程](CHARTER.md) |", "| ROOT | Q1 | E | 科学问题展开 | [章程](../outside.md) |"),
            ("PROJECT_MAP.md", "| ROOT | Q1 | E | 科学问题展开 | [章程](CHARTER.md) |", "| ROOT | Q1 | E | 科学问题展开 | [章程](missing.md) |"),
            ("PROJECT_MAP.md", "| ROOT | Q1 | E |", "| ROOT | Q1 | E |"),  # replaced with cycle below
            ("CURRENT.md", "<!-- CURRENT_MAP_NODE: U10 -->", "<!-- CURRENT_MAP_NODE: U09 -->"),
            ("CURRENT.md", "<!-- CURRENT_STATE_BEGIN -->", "<!-- CURRENT_STATE_BEGIN -->\n<!-- CURRENT_STATE_BEGIN -->"),
            ("CURRENT.md", "<!-- CURRENT_MAP_NODE: U10 -->", "<!-- CURRENT_MAP_NODE: U10 -->\n<!-- CURRENT_MAP_NODE: U10 -->"),
            ("PROJECT_MAP.md", "<!-- MAP_NODES_END -->", "<!-- MAP_NODES_END -->\n<!-- MAP_NODES_END -->"),
            ("PROJECT_MAP.md", "| GAP-01 |", "| BAD |"),
            ("PROJECT_MAP.md", "<!-- MAP_GAPS_END -->", "| GAP-01 | other | recover |\n<!-- MAP_GAPS_END -->"),
            ("PROJECT_MAP.md", "<!-- MAP_EDGES_END -->", "| ROOT | Q1 | E | duplicate | [章程](CHARTER.md) |\n<!-- MAP_EDGES_END -->"),
            ("PROJECT_MAP.md", "| ROOT | Q1 | E | 科学问题展开 | [章程](CHARTER.md) |\n", ""),
            ("PROJECT_MAP.md", "| ROOT | Q1 | E | 科学问题展开 | [章程](CHARTER.md) |", "| ROOT | Q1 | E | research | [old](https://github.com/www51cy/chatgpt_asm/blob/main/CHARTER.md) |"),
        ]
        cases.extend([
            ("PROJECT_MAP.md", "status=DRAFT;", "status=ACCEPTED;"),
            ("PROJECT_MAP.md", "审阅草稿 v0.2", "审阅草稿 v0.3"),
            ("PROJECT_MAP.md", "审阅草稿 v0.2", "审阅草稿 v0.20"),
            ("PROJECT_MAP.md", "断点 GAP-01。", "断点 GAP-99。"),
            ("PROJECT_MAP.md", "| GAP-01 | missing input | recover source |\n", ""),
            ("GOVERNANCE.md", "## 0.1 阅读顺序", "| extra | reason | duty | boundary | maintain | check |\n## 0.1 阅读顺序"),
            ("PROJECT_MAP.md", "[章程](CHARTER.md)", "[章程](CHARTER.md#no-such-anchor)"),
            ("PROJECT_MAP.md", "断点 GAP-01。", "[无效](#no-such-anchor) 断点 GAP-01。"),
        ])
        cases[22] = ("PROJECT_MAP.md", "<!-- MAP_EDGES_END -->", "| Q6 | Q1 | E | cycle | [章程](CHARTER.md) |\n<!-- MAP_EDGES_END -->")
        root = check.ROOT
        # Isolated fixed contract fixture: ordinary map evolution does not break tests.
        with tempfile.TemporaryDirectory() as tmp:
            try:
                check.ROOT = Path(tmp)
                docs = {}
                for name in check.ROOT_OBJECT_DOCS:
                    docs[name] = "# fixture\n\n> **对象契约**：类型=fixture；初衷=让执行者认识并进入项目；职责=根入口链接与阅读顺序；边界=不记录当前状态、科学裁决或历史流水；维护/验收见 [GOVERNANCE.md](GOVERNANCE.md#root-object-contract)。\n\n"
                for name in ("README.md", "AGENTS.md", "GOVERNANCE.md"):
                    docs[name] += check.ORDER_TEXT + "\n" + check.ORDER_MARKER + "\n"
                docs["GOVERNANCE.md"] += '<a id="root-object-contract"></a>\n## 0. 根对象契约\n| 对象 | 初衷 | 主责 | 边界（不负责） | 维护条件 | 验收 |\n|---|---|---|---|---|---|\n'
                for name in check.ROOT_OBJECT_DOCS + ["decisions/"]:
                    docs["GOVERNANCE.md"] += f"| \x60{name}\x60 | reason | duty | boundary | A 在重大节点/路线变化时更新 | check |\n"
                docs["GOVERNANCE.md"] += "| 任务 HANDOFF | reason | duty | boundary | maintain | check |\n## 0.1 阅读顺序\n"
                docs["CURRENT.md"] += "> **写入规则**\n\n<!-- CURRENT_STATE_BEGIN -->\n<!-- CURRENT_MAP_NODE: U10 -->\n"
                docs["PROJECT_MAP.md"] = docs["PROJECT_MAP.md"].replace("# fixture", "# ASM 项目科研推演网络（PROJECT_MAP · 审阅草稿 v0.2）", 1)
                docs["PROJECT_MAP.md"] += "断点 GAP-01。\n"
                docs["PROJECT_MAP.md"] += "<!-- MAP_META: version=0.2; status=DRAFT; owner=A; snapshot=" + "a" * 40 + " -->\n"
                docs["PROJECT_MAP.md"] += "<!-- MAP_NODES_BEGIN -->\n| " + " | ".join(check.NODE_COLUMNS) + " |\n|---|---|---|---|---|---|---|\n"
                for key, purpose, state in [("ROOT", "固定", "OPEN"), ("Q1", "历史", "OPEN"), ("Q6", "研究", "OPEN"), ("U09", "候选", "OPEN"), ("U10", "前沿", "IN_PROGRESS")]:
                    docs["PROJECT_MAP.md"] += f"| {key} | {purpose} | input | result | {state} | DOCUMENTED | [章程](CHARTER.md) |\n"
                docs["PROJECT_MAP.md"] += "<!-- MAP_NODES_END -->\n<!-- MAP_EDGES_BEGIN -->\n| " + " | ".join(check.EDGE_COLUMNS) + " |\n|---|---|---|---|---|\n"
                for a, b in [("ROOT", "Q1"), ("Q1", "Q6"), ("Q6", "U09"), ("U09", "U10")]:
                    docs["PROJECT_MAP.md"] += f"| {a} | {b} | E | 科学问题展开 | [章程](CHARTER.md) |\n"
                docs["PROJECT_MAP.md"] += "<!-- MAP_EDGES_END -->\n<!-- MAP_GAPS_BEGIN -->\n| ID | 哪条边未完全确认 | 缺什么 / 如何消除不确定性 |\n|---|---|---|\n| GAP-01 | missing input | recover source |\n<!-- MAP_GAPS_END -->\n"
                for name, contents in docs.items():
                    (check.ROOT / name).write_text(contents)
                self.assertEqual(check.check_root_object_contracts(), [])
                for name, old, new in cases:
                    with self.subTest(name=name, mutation=old):
                        file = check.ROOT / name
                        original = file.read_text()
                        self.assertIn(old, original)
                        try:
                            file.write_text(original.replace(old, new, 1))
                            self.assertTrue(check.check_root_object_contracts())
                        finally:
                            file.write_text(original)
            finally:
                check.ROOT = root


if __name__ == "__main__":
    unittest.main(verbosity=2)
