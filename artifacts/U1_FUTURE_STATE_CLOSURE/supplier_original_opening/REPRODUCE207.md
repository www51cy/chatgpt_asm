# §207 部分实验独立复算（零新增拍）
从包根运行：
```sh
sha256sum -c SHA256SUMS
export PYTHONPATH="$PWD:$PWD/bases/U1/G14J/source:$PWD/engineering/interfaces"
python artifacts/U1_FUTURE_STATE_CLOSURE/supplier_original_opening/verify207.py /tmp/verify207_new
```
与封存 verified207.json、routes207.csv、birth_matrix207.csv、recipient_matrix207.csv 比较字节。原始控制及§205基准矩阵是直接复算依赖。run207.py为本轮已执行的冻结程序；禁止自动重复本次预算。run207/seg00..06均COMMITTED，seg07原件有完整状态及尝试gzip但无终点或原生事件，seg08未开始。run207/SHA256SUMS按逻辑原文件名核验（.gz解压），根清单按实际字节核验。独立D审计及完整68488自然实验未完成。
