# L567/D222/G1-C4 冻结基座镜像

**状态：待完整镜像；此目录说明不是机器源码，也不代表镜像已完成。**

唯一批准的来源包：`L567_E2J_remote_bundle_v3.zip`  
SHA256：`bad7a1a19921a6e9a6c375e495a8512d5bf911543b8fe6b8c0aa80692705d700`

镜像必须保留来源包内的相对路径，至少包括：
- `frozen/D213_G1.py` 与 `frozen/asm_vm/`：冻结物理实现；
- `fixtures/worlds.json`：五个历史世界输入（不可遗漏）；
- `run_l567.py`、`checkpoint_l567.py`、`profiles.py`、`verify.py`：执行与恢复适配；
- 测试、协议、报告、结果和逐文件 `SHA256SUMS`。

验收条件：远端文件逐字节SHA256与来源包一致；在干净checkout中运行 `python3.13 -S verify.py` 及 `python3.13 -S -m unittest test_profiles test_checkpoint_l567`；五世界和全部测试通过。完成之前，L567远端镜像与CI状态保持未完成。
