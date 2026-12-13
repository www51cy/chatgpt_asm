# §180 复算

固定输入 ad31358d49456c9ba3eb346fb4bdf70bff9d4103，候选预注册 7402074c78e961240a43a02fa27d6b584bad847b。冻结基座源码在 bases/U1/G14J/source，必要的完整候选及接口在 engineering。输入依赖：§178 run178 的七原件及 SHA256SUMS、run178.py（仅复用函数）；§179 source_compare179.csv、evidence179.json、run179/recovered/{keep,withdraw}/events.json.gz；本轮完整 run180 原件。不需要全历史包。

在包根目录执行（零机器拍审计）：

```
PYTHONPATH=.:engineering/interfaces:bases/U1/G14J/source python artifacts/U1_FUTURE_STATE_CLOSURE/product_feedback_consumer/audit180.py
PYTHONPATH=.:engineering/interfaces:bases/U1/G14J/source python -m unittest discover -s engineering/interfaces -p 'test_checkpoint.py'
```

run180.py --preflight 仅恢复开局、验证历史输入和代数，但会重写协议；归档复算优先直接使用 audit180.py。若另获 A 的明确动态授权，复制到独立目录、移走 run180 后运行 run180.py，严格单次68488拍。现有run180不得覆盖或重跑。此包不包含独立D审计，也没有同候选匹配操作数撤销。
