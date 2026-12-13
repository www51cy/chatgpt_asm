# §200 复算

在解压根目录执行（Python 3，勿使用 -O）：

```bash
sha256sum -c SHA256SUMS
export PYTHONPATH="$PWD:$PWD/bases/U1/G14J/source:$PWD/engineering/interfaces"
T=artifacts/U1_FUTURE_STATE_CLOSURE/coexisting_branch_condition
python "$T/verify200.py"
python -m unittest test_checkpoint test_state_matrix
```

零新增机器拍。另如需动态复算，在新的整份解压副本内删除该副本的 run200 目录后执行 `python "$T/run200.py"`；不得删除或覆盖封存原件。固定起点、输入和预算，不进行搜索。run200/SHA256SUMS 列逻辑文件名及解压内容哈希。控制直接依赖§195前缀及§191完整后缀；§195清单仅核验 start.json.gz 和 states.jsonl.gz 两项，不包含其余历史原件。
