# O1 旧M8形成规则P与新聚合q的联合保持、合成消费者关系与容量/连续性边界

- 任务：`O1_JOINT_OLD_P_FUNCTION_AND_NEW_Q_CONTRIBUTION_PRESERVATION_IN_LEGAL_PRODUCTION`
- 角色：B（数学研究）；输入基线 `fd5d68ec51980019452e2c8b8d8b56f2bd9bfea9`
- 固定证据/工件：`artifacts/O1_JOINT_OLD_P_FUNCTION_AND_NEW_Q_CONTRIBUTION/`（`o1_joint_checker.py` SHA256 `9a47dd5968eff40208f541570c991b532e6506a6e9e421b733cc1014cac845cf`、`o1_result.json`、`test_o1_joint.py`）；61 pins由checker核对。
- 证据等级：FACT（冻结归档提取/有限代数/合成合法夹具）；非自然历史/非原生运行。

## 1. 归档旧P功能基准与零权因果缺口（固定 M8 九步工程链）

从 D M8 九步链独立提取：

- step3 形成（chain index2, base24）：`new_p=[1,0,2,2]`，即旧 M8 `P=(0,2,2)`；`payload_ysum=[1,1,0]` 即 `q=x+2y=(1,1,0)`；来源产品 `x=(2,2,1), y=(1,1,1)`；形成 `R=(2,2,0)`。
- 后续6个关联生产/反馈记录（archived step4–9）中，按记录R的纯公式：

| 归档步 | R | 旧P记录/公式输出 | 纯公式q输出 | 不同 |
|---|---|---|---|---|
| 4,7 | (2,1,1) | (1,0,2) | (0,0,1) | 是 |
| 5,8 | (2,2,2) | (2,0,2) | (1,2,1) | 是 |
| 6,9 | (2,1,0) | (2,0,2) | (0,2,2) | 是 |

六次均不同、涉及3个加工条件；它们是6个关联出现，不是6次独立实验；q输出为固定条件纯公式反事实，不是实际替换机器轨迹。所有后续形成中 base24 产品在来源排序为第3位，加权 product 系数 `(2+1) mod 3=0`：实际生产/读取/反馈/进入来源列表不等于对后续形成有非零有效因果贡献；其他因果路径未排除。此与 D O1 anchor 结果一致。

## 2. 联合(P,q)代数与碰撞界

固定 R、两个有序源系数 a,b∈F3³，实际 M8 `x=A_R a+d(R)`, `y=A_R b+d(R)`，`P=(A_R+I)a+(2A_R+I)b+c(R)`，`q=x+2y=A_R(a+2b)`。枚举27R×729系数对：

- `rank A_R =0/1/2/3` 时，联合 `(P,q)` 不同状态数/最大纤维为 `27/27`、`81/9`、`243/3`、`729/1`（R数1/2/6/18）；18个满秩R下 `(P,q)` 联合单射729、纤维1。
- 对每个满秩R，固定q的纤维含 **27个不同旧P值**（q-only投影每q纤维27旧P）。碰撞见证 R=(2,0,0)：`a=b=(0,0,0)` 得 `P=(0,2,1),q=000`；`a=b=(0,0,1)` 得 `P=(0,2,0),q=000`：同q不同P。满秩后来R下旧P函数 `eval_rule(P,R)` 可区分这两种P（在F3上A_R可逆）。
- 因此仅用q替换P会在旧P有效功能需要被区分时丢失旧P行为（D N1完整checkpoint碰撞反例）；联合保持满秩情形需要 `(P,q)` 6 trits信息量。该信息量下界不自动推出必须扩92格，也不要求保留全部历史来源身份/每版本；须先声明要保留的未来有效功能等价类。

## 3. 合成局部联合消费者关系

在合成合法完整冻结夹具中，用两个独立 signed rule unit 保存旧P和新q：base0 `p=(1,P)`，base12 `p=(1,q)`；实际R由完整状态对内部 `runtime_operand` 计算（无外部expected_R、无R侧块）。联合消费者关系（`joint_consumer_form`）：

1. 要求当前材料恰有2个 signed recognized units，且二者 token_ready=1（拒绝被动 not_ready 库存/第三unit）；
2. 读实际材料系数 `P,q`，计算联合规则 `w=P+2q`（模3），在第一个空对齐 span（夹具base24）写 signed consumer unit `p=(1,w)`、f/check并更新全部6 markers；
3. 对三个 ready units 执行实际材料 production+feedback：product三格 `eval_rule(p,R)` 实际写入（非HOLE）、token/ack写回、feedback校验接受；完整checkpoint合法往返。

结果（三个归档R 211/222/210）：
- 旧P unit产品输出精确匹配归档 `102/202/202`；q unit产品输出匹配 `001/121/022`；consumer输出 `eval_rule((1,w),R)` 为 `[1,0,0]/[1,2,1]/[2,1,1]`；旧P与q输出不同。
- 因果反事实：q改0→旧P输出不变、consumer输出改变；改旧P→旧P与consumer输出均改变；碰撞对 `(P=(0,2,1),q=000)` vs `(P=(0,2,0),q=000)` 的完整checkpoint不同、旧P/consumer输出不同；交换两源role改变w；token not_ready拒绝。
- 释放q unit（清其12格span并重算markers）后旧P unit与consumer unit `[0,24]` 仍识别，旧P输出与consumer输出保持，checkpoint合法；代数上 `w=P+2q` 使 `q=2(w-P)`（mod3），故旧P+w保留 q 信息。
- 消费敏感性（固定P变化q27种）：consumer输出不同数按R分布 `1/3/9/27`，对应R数 `1/2/6/18`；26个R中q移除改变consumer输出，`R=0` consumer输出不敏感。材料保持/单次消费/全27R可辨/递归积累仍不同层次。

## 4. 容量、连续性与来源边界

- **容量**：canonical7旧布局仅余 `[90,91]` 两格9态；旧P（unit p 3 trits）之外独立q需再加3 trits=27态 >9；product格每拍被production覆写；unit p/f/check/markers被signed recognition/feedback/org markers占用；H是冻结 legacy 历史非免费存储。上述局部消费者关系使用额外 signed unit槽（夹具3 units，≤6可用），若同时保留全部7旧units并新增consumer/q unit，须替换旧unit或证明其功能冗余/改变字段状态；不一般性推出必须扩92格。
- **连续性/生产资格**：合成夹具由人工合法 `HistoryWorld` 对构造（tick/token/H材料调整使实际R匹配）；无真实合法G1转移边、旧footprint仲裁、accepted production历史或连续H/cursor/tick链；非自然历史/非自然可达。拒绝not_ready测试只限本原型规则，不替代真实旧M8形成/生产路径证明。
- **来源/版本**：状态保存的是当前规则材料P,q和w，不是历史来源身份/生产版本/轨迹凭证；实际R由状态公式计算，不认证历史R（468类同值歧义未解决）；归档旧P输出为引用归档复算，不是O1原生轨迹。若要求历史来源/版本或原生连续性，须另立精确候选/合法完整前像/预算/停止条件并授权；本结果不外推Stage9/10/D04或自然演化。

## 5. 结论边界

O1 本交付为：归档旧P基准/零权缺口独立复核 + 联合(P,q)碰撞/纤维代数 + 合成合法夹具局部联合消费者与真实下游材料写入/feedback + 释放q后保留与因果负控 + 精确容量/连续性/来源边界。它证明的是局部合成关系可在现有92格（少量units）中同时表达旧P规则行为与新q规则贡献并区分碰撞对；不证明真实历史连续性、完整旧footprint/资源验收、自然可达性、所有7旧units同时保持或整机机制积累。若A/D要更进一步，需解决满7容量/旧功能冗余、真实合法production边/旧footprint/资源、来源版本及原生授权；不能自动扩格/标签/自然。
