# M2 复算

从仓库根运行，Python非-O、Node可用，可信独占的新工作目录。固定M1原件及D04/D09原源码按输入HEAD继承。以下两条运行必须串行，不得使用已有输出目录。每条68个固定合成单元，不授权自然运行。

```sh
sha256sum -c artifacts/D09_MULTITICK/SHA256SUMS
sha256sum -c artifacts/D09_MULTITICK/REVIEW_SHA256SUMS
python -B engineering/d09/multi/evidence.py artifacts/D09_MULTITICK
python -B engineering/d09/m2/benchmark.py baseline /tmp/m2-baseline-new
python -B engineering/d09/m2/verify.py /tmp/m2-baseline-new
python -B engineering/d09/m2/benchmark.py resident /tmp/m2-resident-new
python -B engineering/d09/m2/verify.py /tmp/m2-resident-new
python -B engineering/d09/m2/faults.py /tmp/m2-resident-new
```

`benchmark`复用M1 run.py 227项操作与原无观察unit作为字节对照；原协调器仅外部计时包装，将每个worker替换为同逻辑计时版本。`verify`重新检查每臂原观察访问及矩阵、事件、关联、全部事务表、四段原件，与M1比较。`faults`只在已完成历史的临时副本运行，不追加机器单元。计时会随宿主、文件系统及缓存改变；不将历史Node24/Python3.12的计时与本次直接比较。`timings.json.gz`记录每次实际worker调用原值（每列按columns；null为缺项）以及每单元时长/RSS、Python调用计数和时间、完整流程及最终水位。原操作log及plain引用M1（逐字节/逐项等价），非新生成无观察臂。`raw/SHA256SUMS`列解压原件名。经理结果不代替独立D验收。
