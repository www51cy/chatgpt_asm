# §199 复算

在解压根目录执行（Python 3，标准库，勿使用 -O）：

```bash
sha256sum -c SHA256SUMS
export PYTHONPATH="$PWD:$PWD/bases/U1/G14J/source:$PWD/engineering/interfaces"
T=artifacts/U1_FUTURE_STATE_CLOSURE/cross_layer_rule_identity
python "$T/verify199.py"
python -m unittest test_checkpoint test_state_matrix
```

零新增机器拍。verify199 读取原始§191与§197 common、§198实际词CSV，重新构造匹配切点并核对预注册，比较本轮原件与控制，恢复完整终点并重建派生CSV和JSON。依赖的§197仅复制 common 和原清单（其余历史原件不属于本轮直接依赖）；程序仅校验清单中的 common 条目。动态复算须另在整份解压副本内删除该副本的 run199 后执行 `python "$T/run199.py"`；不得删除或覆盖封存原件，固定同起点同预算。时间字段及 gzip 头不作为确定性轨迹等价条件。没有在本轮追加动态复算。
