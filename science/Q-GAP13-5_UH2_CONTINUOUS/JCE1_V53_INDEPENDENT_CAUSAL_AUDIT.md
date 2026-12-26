# D · AUD-943—948 | JCE-1 v53 独立因果审计

- 受审 HEAD：`40709cbea878363aa07eead631358658735404bb`（A，基于 D v52 审计）。
- 结论：**LIMITED ACCEPTANCE / RECURRENT PRODUCTIVE CONTRIBUTION NOT ESTABLISHED / SET-LEVEL COUNTEREXAMPLE**。接受 v52 CPX 纠偏与 JCE-1 有限逐映射状态差异端点；不接受以终点可派生、早期贡献和 Eff 交叠即推导旧机制生产性更新的强解释。独立计算表明三个 JCE 阳性轨迹均无已证实的后续旧映射因果贡献，并发现 CONS1 双旧映射的联合历史作用被逐映射端点漏检。

## AUD-943 原件身份及复现
- 远端差异仅六文件（CURRENT、HANDOFF、A 裁决、分析程序、结果及 SHA manifest）；冻结物理与原始证据未改变。完整分析源码 SHA256 `fadd289b7f674cdf56092906101bf324e46275a2a48f82de18d112ef43de2654`、Git blob `73e1fa068f79f56e054ab2d424680690a66517bc` 匹配。
- 完整分析实际复跑；原始生成 JSON SHA256 `a3e80ebcb4fa0a31bb7524dfa2e336de4e4a3d996f59e880a0c2c8c36e28c6bc`，与远端不等。定位为 JCE 中 `old_renewal_keys` 从 set 遍历生成的列表顺序；仅将三个双键列表（两份重复 JCE 对象）排列为相反字典序，即恢复远端完整证据 SHA256 `6ebc50004a00f93485e93147e19bfbcde0a05b0aece37004bfba7ac466237e0b`、Git blob `1b3728030b4d1bd902970b45936528360cfba084`。这不是无条件逐字节确定性：建议 A 对集合生成的列表排序并回归校验；本轮未修改受审分析器。
- 16/16 依赖哈希通过。完整分析调用保护及独立复算调用保护均未观察到原生整机转移入口；后者还禁止 INPUT/AGE/GATE 入口。无新原生拍、无预算消耗。

## AUD-944 CPX 纠偏复核
- 单独 stage0/1/2 抑制，以及 6 阶段持续抑制（实际命中0—3），完整 rows/history/成本/实际材料写入均与基线一致。actor1 冗余的有限轨迹因果反例成立，旧 CPX joint witness 撤回正确；不得外推为一般冗余。

## AUD-945 JCE-1 独立复算
- 不调用 A 的 relation_stage_model/compose_subset：独立使用冻结 derive、native composition helper、latent history；校验 5×4=20 个基线阶段、19 个精确 map 持续抑制（9 old、10 new）、76 个抑制阶段记录（整条 stage record 精确对照），全部 COMMIT/Q/GRANT。CPX 六阶段纠偏四种抑制另行复算。
- fixed8、continuous、BASE2 按 A 的定义为 joint true；CONS1、CPX 为 false。完整状态差异和 JCE 的有限布尔量可复现。注意 archived 指起点来自档案，后续是 relation-only 接续，不是已归档的真实连续原生转移。

## AUD-946 生产性更新反例（新的独立计算）
- 保留所有较早阶段的基线状态，只从各后续阶段抑制精确 old map；另从 stage1 起同时持续抑制全部初始 old maps。四个 JCE joint-old 阳性精确键结果：

| 轨迹 | 键 | 基线参与阶段 | 首次因果状态差异 | 后续独立抑制差异 |
|---|---|---|---|---|
| fixed8 | 121a2a75 WRITE(2,48) | 0,1 | stage0 rows(0,12) | stage1 零 |
| fixed8 | f8790980 WRITE(1,48) | 0,1 | stage0 rows(0,9) | stage1 零 |
| continuous | 9c7f17b3 WRITE(2,48) | 0,1,2 | stage0 rows(0,11) | stages1、2 均零 |
| BASE2 | 121a2a75 WRITE(2,48) | 0,1 | stage0 rows(0,12) | stage1 零 |

- 四个键均可在 stage3 派生，但 stage3 **无一个参与**。后续各单次抑制的 rows/history/cost 均完全相等；三个阳性轨迹从 stage1 起同时持续抑制全部 old maps，四阶段完整 rows/history 也全部相等。这排除在该限定轨迹上由后续旧映射集的可测作用所支持的强“更新”解释（不排其它环境或更长时间的维护作用）。
- JCE true 证明的是一次旧贡献、另一映射贡献、旧映射仍可派生及 next-stage Eff 与差异坐标交叠的联合端点，不是再次发生的旧生产性贡献。consumer 标志是 baseline participant 的 Eff 与 rows/history 差异坐标集合交叠，Eff 包括目标旧值、对齐表窗口及 epoch 等；必须进一步区分实际值读取、历史消费、合成实际作用及后继输出的反事实变化，不能单独认证真实因果消费。建议将 joint 名称和 CURRENT/HANDOFF 主张限定为 availability + initial contribution，不称 productive renewal。

## AUD-947 集合层反例（新的独立计算）
- CONS1 的两个旧映射 121a…、f879… 各自持续抑制时完整状态全等，复现 A 的 per-map negative。
- 但从 stage1 起**同时**抑制两个旧映射，stage1 到3 的 H(0,10) 基线=0、干预=2，rows 完全相同。自 stage0 同时持续抑制两者得到同样差异。说明单个无边际因果作用不推出集合无因果作用；两个旧映射具有可替代的历史消耗贡献。该实验只证明潜在历史状态的共同差异，不证明实际输出改变或递归积累。需保留集合级别反事实，并区分冗余、互补和真实生产性结果。

## AUD-948 裁决
- 接受 v53 对 CPX 的纠偏、19 个逐映射有限端点和三个弱联合端点，但不接受生产性重复更新或旧/新增组织累计的强结论。下一工作对后续时间区间定义独立干预、必要时最小抑制集合，验证旧功能是否真实再贡献；对 history-only 后继影响必须证明确有消费及产出。不要用更多构造变体替代该判据。
- 原始材料、冻结物理与原生运行预算未修改。GAP13/U10/共同 Φ OPEN，Stage 9b/10 未通过；92 格仍为研究对象，非结构目标。审计不签发运行准入，不授权新自然运行。
- 独立复算脚本 `verify_jce1_v53_independent.py` SHA256 `bd9a93bd27aa380e5897b334f94e8e4047f253362586e629912ce25c84cd4f10`；结果 `jce1_v53_independent_result.json` SHA256 `14736dd60a46649a5e2199a69a89122beb29eeeffe019a1dbd5775e72c7810b4`。
