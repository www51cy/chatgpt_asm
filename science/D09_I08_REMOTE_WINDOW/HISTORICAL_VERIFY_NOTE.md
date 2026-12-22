# 历史审计脚本依赖说明

`tail_budget_audit_verify.py` 是固定历史审计程序（SHA256 `c45ae43a…`，记录在 `TAIL_BUDGET_AUDIT.md` 与 `tail_budget_verified.json`），审计对象是历史 HEAD `7fabe7c4…` 及当时的远端分支引用 `engineering/e1-e2-u1-matrix-contract`、`i08-window-lease-rehearsal-20261220`。

2026-12-22 分支整理后这些远端分支已归档为 `archive/...` 标签；脚本仍保留原字节和固定提交断言，不在当前 HEAD 重新运行，以免改变历史审计身份。需要复查历史结果时使用原审计提交与标签对应提交；当前活动入口以 `main` 为准。
