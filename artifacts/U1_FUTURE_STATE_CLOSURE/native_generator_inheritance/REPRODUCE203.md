# §203 复算
从离线包根目录执行（Python 3，不用 -O）：

```sh
sha256sum -c SHA256SUMS
export PYTHONPATH="$PWD:$PWD/bases/U1/G14J/source:$PWD/engineering/interfaces"
T=artifacts/U1_FUTURE_STATE_CLOSURE/native_generator_inheritance
python "$T/census203.py" "$PWD" /tmp/census203
cmp /tmp/census203/evidence203.json "$T/evidence203.json"
python "$T/verify203.py" "$PWD" "$PWD/$T"
python -m unittest test_checkpoint test_state_matrix
```
动态复算仅使用副本及全新输出目录：`python "$T/run203.py" "$PWD" /tmp/run203-new`，共17266拍，不能覆盖原件。继承§200/201原件，复用15359共同切点，不重跑已完成的自然对照。原始账本按独立gzip/逻辑SHA保留。
