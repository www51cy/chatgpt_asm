# §205 零拍复算
从解压包根目录执行（Python 3，不用 -O）：

```sh
sha256sum -c SHA256SUMS
export PYTHONPATH="$PWD:$PWD/bases/U1/G14J/source:$PWD/engineering/interfaces"
T=artifacts/U1_FUTURE_STATE_CLOSURE/production_opportunity_closure
mkdir -p /tmp/asm205-recheck
python "$T/verify_input205.py" "$PWD"
python "$T/analyze205.py" "$PWD" /tmp/asm205-recheck
python "$T/positive205.py" "$PWD" > /tmp/asm205-recheck/positive205.json
cmp "$T/evidence205.json" /tmp/asm205-recheck/evidence205.json
cmp "$T/opportunity205.csv" /tmp/asm205-recheck/opportunity205.csv
cmp "$T/positive205.json" /tmp/asm205-recheck/positive205.json
PYTHONPATH="$T:$PYTHONPATH" python -m unittest test_segment205 test_incremental_checkpoint test_checkpoint test_state_matrix
```

本轮没有新机器原始账本；复用 §200 与 §204 的必要原件。§204 仍为 INTERRUPTED，禁止重启其旧预算。`segment205.py` 是局部适配器，不能作为现有 §204 动态运行入口。仅新授权可使用，经实际整机前置验收后方可执行。
