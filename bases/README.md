# 冻结基座目录规范

本目录放机器基座及其精确版本的冻结来源；经A裁决可登记明确标识的独立未冻结研究候选。机器源码与工程适配器、数学程序、实验结果分开管理。

## 当前权威位置

### U1

- 精确profile：`U1/G14J`
- 原始机器源码入口：`U1/G14J/source/asm_core/bootstrap.py`
- 主要状态/执行实现：`U1/G14J/source/asm_core/`
- 冻结文件清单：`U1/G14J_mirror.sha256`
- source pin：`510d1520f`
- 当前工程验收仅覆盖：`historical-bootstrap-path-b`

**不要移动、复制或重命名现有U1源码目录。** U1运行适配器在 `../engineering/adapters/u1_g14j.py`，检查点适配器在 `../engineering/adapters/u1_checkpoint.py`；它们不是机器源码。

### L567

L567 的精确 profile 是 [L567/D222/G1-C4](L567/D222/G1-C4/)。工程分支已按批准的 v3 包镜像，并通过本地复算及检查点测试。远端验收状态见 [CURRENT](../CURRENT.md)。

批准包的镜像布局：

```
bases/
  L567/
    D222/
      G1-C4/
        frozen/
          D213_G1.py
          asm_vm/
        fixtures/
          worlds.json
        run_l567.py
        checkpoint_l567.py
        profiles.py
        verify.py
        test_profiles.py
        test_checkpoint_l567.py
        FROZEN.sha256
        SHA256SUMS
        README.md
        PROTOCOL.md
        E2D_CHECKPOINT_REPORT.md
        results/
```

该目录采用独立profile bundle布局，因为当前L567运行器使用相对目录 `frozen/`、`fixtures/`；镜像时保留其相对布局可避免无必要改写运行代码。这里的 `frozen/` 才是L567原始机器源码；同目录的runner、fixtures、测试和报告是该profile的可复算封装，不是物理内核源码。

正式镜像输入只能使用已复核的 `L567_E2J_remote_bundle_v3.zip`，SHA256：

`bad7a1a19921a6e9a6c375e495a8512d5bf911543b8fe6b8c0aa80692705d700`

L567 镜像文件已入库；历史本地复算、8项测试及 Actions 记录见 [CURRENT](../CURRENT.md)。

## 独立未冻结研究候选（不属于当前冻结权威）

- [U1-R](U1-R/README.md)：唯一共享内核 `src/u1r` 的独立工程候选（含 G1 动态历史与私有 `formation_trial` 验证路径）；形成候选获 D 限定 PASS，D04 完整成本精化仍在进行，未冻结、未授权新自然运行。U1/L567原目录不变。全局状态见 [CURRENT](../CURRENT.md)。

## 最小单元参考快照（非整机基座）

- [MINIMAL_UNIT](MINIMAL_UNIT/PROVENANCE.md)：从 `urd_lab/brw`（源提交 `c7dd2af89`）收入的 BR-W 最小单元代码、核心规格、测试与脚本快照；快照内自检 17/17、脚本及五组测试通过（2026-12-21 记录，2026-12-22 恢复至 main；逐文件 SHA 见 [SHA256SUMS](MINIMAL_UNIT/SHA256SUMS)）。它只作 U1 下一代迭代的数学/结构参照，**不是** U1/L567 那样的整机基座，不参与任何自然运行，不改变冻结 U1/L567/I08；声明与边界见 [PROVENANCE](MINIMAL_UNIT/PROVENANCE.md)，谱系见 [MINIMAL_UNIT_TO_92](../design/MINIMAL_UNIT_TO_92.md)，迭代原则见 [U1_NEXT_ITERATION_PRINCIPLES](../design/U1_NEXT_ITERATION_PRINCIPLES.md)。

## 规则

1. 一台机器一个权威基座目录；精确profile/版本作为子目录。
2. 冻结源码只保留一份权威副本，不放入 `engineering/`。
3. 适配器、统一接口放 `engineering/`；数学定义与证明放 `mathematics/`；实验账本放 `artifacts/`。
4. 不把不同profile的源码混在同一目录；不以共享92格表示推断物理相同。
5. 冻结清单必须逐文件校验；任何变更建立新profile/候选，不覆盖冻结版本。
