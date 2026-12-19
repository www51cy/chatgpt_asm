# U1 冻结来源目录

U1的权威源码位置保持不变：

`bases/U1/G14J/source/asm_core/`

- 机器入口：`G14J/source/asm_core/bootstrap.py`
- 状态律入口：`G14J/source/asm_core/state.py`
- 指令及执行实现：`G14J/source/asm_core/_bootstrap/`
- 文件清单：`G14J_mirror.sha256`
- 精确source pin：`510d1520f`
- 精确profile：`historical-bootstrap-path-b`

运行和检查点适配器不在本目录：
- `engineering/adapters/u1_g14j.py`
- `engineering/adapters/u1_checkpoint.py`

适配器调用本目录冻结源码；不得复制源码到engineering或修改本目录来适配其他profile。

本次CI通过只覆盖上述精确profile，不代表全部历史U1版本。
