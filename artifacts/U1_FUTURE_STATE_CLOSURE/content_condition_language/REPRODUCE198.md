# §198 已保存证据的零拍核验

在解压根目录执行（Python 3，勿用 -O）：

```bash
sha256sum -c SHA256SUMS
export PYTHONPATH="$PWD:$PWD/bases/U1/G14J/source:$PWD/engineering/interfaces:$PWD/artifacts/U1_FUTURE_STATE_CLOSURE/recursive_product_feedback"
T=artifacts/U1_FUTURE_STATE_CLOSURE/content_condition_language
python "$T/verify198_partial.py"
python -m unittest test_checkpoint test_state_matrix
```

`run198.py` 为实际预注册运行器；本轮禁止再次启动。`run198` 保存起点和完整逐拍状态、尝试完成行，不存在终点及原生事件。上游§195只包含实际使用的start/states两原件及原清单，不声称该上游全清单均在本包；§191为完整直接对照。原始清单逻辑名核验gzip解压字节；根SHA256SUMS核验实际封装成员字节。`word198_partial.csv` 是逐拍节点读出的诊断，不是原生事件。`console198.txt` 为工具输出记录，不是事件账本。不能从节点状态补造原始全状态、原生取指或槽时序。
