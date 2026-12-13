# §201 独立复算

在解压根目录执行（Python 3，勿用 -O）：

```bash
sha256sum -c SHA256SUMS
export PYTHONPATH="$PWD:$PWD/bases/U1/G14J/source:$PWD/engineering/interfaces"
T=artifacts/U1_FUTURE_STATE_CLOSURE/native_recursive_rule_chain
X=$(mktemp -d)
python "$T/extract201.py" "$PWD" "$X"
cmp "$T/evidence201.json" "$X/evidence201.json"
cmp "$T/selfwrites201.csv" "$X/selfwrites201.csv"
cmp "$T/chains201.csv" "$X/chains201.csv"
python "$T/verify201.py" "$PWD"
python -m unittest test_checkpoint test_state_matrix
```

上面零新增机器拍。动态复算仅在新解压副本内移动原 run201 目录到该副本其他位置后运行 `python "$T/run201.py" "$PWD"`，固定协议22,132拍，禁止覆盖封存原件。原始清单列逻辑文件名和解压内容哈希。控制直接依赖§200的六项原件及该固定物理，不需要§191/195全量原始文件，不混旧历史档案。控制22132终点只有逐拍节点行；撤销起止完整检查点保存。程序/证据的观察与因果边界见RESULT201.md。
