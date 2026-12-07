# 执行工具
用于可复算运行、独立核验、观察器、完整检查点及归档。工具不得隐式改变冻结机器动力学。检查点需包含所有未来相关状态并通过连续/续算一致性测试。已有 [G14-J复算入口](verify_g14j_e4i.py) 和E5-S4至S9实验工具。历史复算日志见 [E4-I](../artifacts/E4I/selfcontained_replay.log)；实际远端干净克隆及CI仍待验收。

## Stable verification entry

From a clean repository checkout, run:

```bash
python tools/verify_g14j_e4i.py
```

This is the verified entry for the exact frozen G14-J `historical-bootstrap-path-b` profile only. It pins Python 3.13.5, checks the 119-file frozen mirror and source aggregate, runs the engineering/observer/GF(3) test suite, and executes the five-cut CSV checkpoint/restore replay. It is not a generic runner for every U1 variant and does not dispatch L567. The same command is used by `.github/workflows/engineering-verify.yml`.

No cross-base fallback is allowed: an unsupported or missing base must fail explicitly rather than silently substituting G14-J.
