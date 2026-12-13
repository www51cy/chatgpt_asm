# 复算 §197

在解压根目录执行（Python 3.13，标准库，无网络；确保未用 python -O）：

```bash
sha256sum -c SHA256SUMS
export ASM_ROOT="$PWD"
export PYTHONPATH="$PWD:$PWD/bases/U1/G14J/source:$PWD/engineering/interfaces:$PWD/artifacts/U1_FUTURE_STATE_CLOSURE/recursive_product_feedback"
T=artifacts/U1_FUTURE_STATE_CLOSURE/inherited_condition_formation
python "$T/verify197.py"
python -m unittest test_checkpoint test_state_matrix
```

上面零新增机器拍。另如需独立动态复算，在新的空目录复制原始 `run197.py` 和 `verify197.py` 后运行，避免覆盖封存原件：

```bash
R=$(mktemp -d)
cp "$T/run197.py" "$T/verify197.py" "$R/"
python "$R/run197.py"
python "$R/verify197.py"
cmp "$T/verified197.json" "$R/verified197.json"
cmp "$T/matrix197.csv" "$R/matrix197.csv"
```

原始 run197/SHA256SUMS 列逻辑名；gzip按解压内容核验，不依赖mtime。raw191、raw196原清单保留原格式。动态复算仅供用户或独立审计，本轮没有再次运行。
