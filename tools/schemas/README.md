# 治理最小 schema

本目录提供面向新记录的最小 JSON schema，不替代现有历史证据格式，也不要求批量回溯转换。

- `run_manifest.schema.json`：新运行/实验的 `asm.run-manifest.v1`，至少绑定 `run_id`、预注册与代码 commit、输入 manifest、环境、预算、输出、状态与证据。
- `status.schema.json`：结构化状态项 `asm.status.v1`，状态枚举与 `GOVERNANCE.md` 一致。

使用原则：先提交预注册，再产生运行 manifest；原始证据只追加；派生页面回链到版本和证据。校验由 `tools/check_repository.py` 检查 schema 文件存在且可解析；具体记录可由项目现有验证器按此 schema 校验。
