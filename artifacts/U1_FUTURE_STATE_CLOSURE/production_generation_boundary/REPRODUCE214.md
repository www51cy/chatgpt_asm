# §214 零新增机器拍复算

从同一输入仓库或自包含离线包根执行：

```sh
export PYTHONPATH="$PWD:$PWD/bases/U1/G14J/source:$PWD/engineering/interfaces"
python artifacts/U1_FUTURE_STATE_CLOSURE/production_generation_boundary/verify214.py
```

需要§210四臂run210完整原件及32项逻辑SHA清单、§200 run200/states.jsonl.gz、固定基座/候选、run206.py、segment205.py与checkpoint接口。原始明文按清单解压核验，已gzip原件不更改。程序重建四臂完整起止状态、检查观察非干扰和门提案，不调用机器step。期望94行提案、4行摘要、2192归档拍、0新增拍，派生文件SHA见verified214.json。§213证据为直接前置科学资产，不重复其动力学。
