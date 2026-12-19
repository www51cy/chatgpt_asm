# §202 复算
从离线包根目录执行（Python 3，不用 -O）：

```sh
sha256sum -c SHA256SUMS
export PYTHONPATH="$PWD:$PWD/bases/U1/G14J/source:$PWD/engineering/interfaces"
T=artifacts/U1_FUTURE_STATE_CLOSURE/native_rule_coexistence
python "$T/census202.py" "$PWD" > /tmp/evidence202.json
cmp /tmp/evidence202.json "$T/evidence202.json"
python "$T/verify202.py" "$PWD" "$PWD/$T"
python -m unittest test_checkpoint test_state_matrix
```
动态复算仅在副本内以全新目录作为run202.py第二参数执行，预算13546拍；不覆盖原件。该程序直接恢复§201完整共同切点，使用§200原生事件与§201原始记录，不需要重跑共同前缀或已有两臂。程序SHA见protocol202.json；动态运行输出gzip，逻辑原件清单见run202/SHA256SUMS。完整检查点与逐拍账本用于反事实验证；控制窗口终点无单独checkpoint。CSV为观察输出。
