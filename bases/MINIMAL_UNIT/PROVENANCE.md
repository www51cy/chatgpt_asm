# MINIMAL_UNIT 快照来源与边界

**2026-12-21 A · 从 `urd_lab/brw` 收入的最小单元参考快照（只读来源，不改原目录）**

## 来源身份（实核）

- 源目录：`/root/instructkr-claude-code/urd_lab/brw`
- 源仓库：`instructkr-claude-code`，`main` HEAD `3d164d4012b81926f199d0e70aad725da3316936`
- `brw` 最后受版本控制提交：`c7dd2af89`（2026-12-03，`feat(brw): 增加包内自证入口 selfcheck/__main__`）
- 复制时 `urd_lab/brw` 工作树无未提交改动（本轮只读源目录）
- 本快照不是整机基座，不替代 `bases/U1/G14J` 或 `bases/L567`；它是最小单元（Z3/729/BR-W/两相位 channel/verifier）的独立参考构件。

## 收入范围

本快照只收入最小单元代码与自足测试所需文件，**未收入** `urd_lab/brw/docs` 其余 1400+ 个历史研究文档，也未收入 `urd_lab/brw/tmp` 其他审计脚本或原始运行账本；这些原件仍留在源目录原位。

| 路径 | 内容 |
|---|---|
| `SPEC.md`、`MANIFEST.md` | 源文档原样副本（MANIFEST 中指向未收入外部文件的条目保持历史原文，不代表本快照含那些文件） |
| `brw/` | 可导入包：`cell.py`、`channel.py`、`history.py`、`kernel.py`、`runtime.py`、`substrate.py`、`witness.py`、`verifier.py`、`selfcheck.py`、`__init__.py`、`__main__.py` |
| `tests/` | `test_brw.py`、`test_runtime.py`、`test_kernel.py`、`test_channel.py`、`test_verifier.py` |
| `scripts/` | `brw_verify.py`、`brw_classify.py` |
| `docs/` | Cell/Runtime/Kernel/PairChannel/Verifier/Substrate/Network/Temporal 最小单元核心规格 |
| `tmp/brw_behavior_merge_results.json` | `test_verifier.py` 所需的 26 类封账夹具 |
| `audit_evidence/` | v0.1 零导入独立复核器及原输出 |

## 本轮复算（2026-12-21，在快照目录内）

均在 `bases/MINIMAL_UNIT/` 下以 `PYTHONDONTWRITEBYTECODE=1 python3 -B` 运行；不联网、不写文件、不改动力学：

| 命令 | 结果 |
|---|---|
| `python3 -B -m brw` | `ALL PASS (17/17)`（范围声明：仅最小单元自身能力；不含 26 类/895/318 等结构数据） |
| `python3 -B scripts/brw_verify.py` | `VERIFY: PASS — all section 6 counts MATCH` |
| `python3 -B scripts/brw_classify.py` | `CLASSIFY: PASS`（36 强规则，order dist `{1:1,2:9,3:8,6:18}`） |
| `python3 -B tests/test_brw.py` | `ALL TESTS PASS` |
| `python3 -B tests/test_runtime.py` | `ALL RUNTIME TESTS PASS` |
| `python3 -B tests/test_kernel.py` | `ALL KERNEL TESTS PASS` |
| `python3 -B tests/test_channel.py` | `ALL PAIR CHANNEL TESTS PASS` |
| `python3 -B tests/test_verifier.py` | `ALL PASS` |

## 使用边界

- 包内 `selfcheck` 只覆盖 L1—L3 的包内可实现能力；`26 类 / 895 / 318` 等结构数据不在本快照自检范围。
- 仍遵守原 `SPEC.md` 与 `MANIFEST.md` 的 scope 红线：不把最小单元工程能力读作 carrier/identity/re-entry/自写回闭环/自然选择/OEE/L4-complete。
- 本快照是 U1 下一代迭代的数学/结构参照，不直接参与 U1/D04 机器物理；若未来构造新候选，须显式声明保留、改动与版本。
- 逐文件 SHA-256 见同目录 `SHA256SUMS`。
