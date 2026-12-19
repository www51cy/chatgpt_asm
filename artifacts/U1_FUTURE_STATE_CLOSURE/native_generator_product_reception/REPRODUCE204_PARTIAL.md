# §204 部分实验零拍复核
本包明确为 PARTIAL；完整自然原件、已恢复共同与干预检查点、截断字节、可互证派生前缀、源码、协议和结果齐备，但缺反事实终点checkpoint及后缀原生事件。不得当作完整运行或第9b验收。

从包根目录执行（Python 3，不用 -O）：

```sh
sha256sum -c SHA256SUMS
export PYTHONPATH="$PWD:$PWD/bases/U1/G14J/source:$PWD/engineering/interfaces"
T=artifacts/U1_FUTURE_STATE_CLOSURE/native_generator_product_reception
(cd "$T/run204/interrupted" && sha256sum -c SHA256SUMS)
python "$T/verify_partial204.py" "$PWD"
python -m unittest test_checkpoint test_state_matrix
```

复核脚本读取未修改的截断gzip，只取两个账本共同支持的完整JSON行；在独立副本中重建派生前缀和矩阵。gzip EOFError 为预期的原件中断状态。`run204/SHA256SUMS`采用逻辑原件名；`interrupted/SHA256SUMS`采用实际截断压缩文件名和原字节SHA。原始`study204.py`与事前协议的源码SHA绑定；不执行其run模式，不覆盖已发生的计算或重试。完整终点不存在。
