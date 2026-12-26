# D-method · JCC1b实际终点宽字符扩展设计独立方法复核（AUD-997–1002）

- 受审 main HEAD: `0ee99d0fcdd7998c7a1e078564a805b96a89465c`，父基线 `8423839e`。新增5项为 CURRENT/HANDOFF、A裁决、设计程序和结果。冻结基座、原生原件、原认领未改。
- 结论：**LIMITED ACCEPTANCE（有限纯模型轨迹、边界、旧机制局部输入后贡献）；CORRECTION REQUIRED（生产归因、拒绝账本和下游消费结论）；NO NATIVE ADMISSION**。
- 此为同一执行者采用独立实现的 D 方法复核，不冒充另一代理或独立第三方签批。仅零原生转移计算；不新增认领、授权、真实自然历史，不改冻结物理、A原文件、CURRENT/HANDOFF。A须据此更新科学认识；本文不是A路线变更裁决。

## AUD-997 原始身份与复现：通过
此前真实原生10次的PASS、45/45原始文件、44/44 manifest原文件内容哈希、18/18锁定文件复核一致；一次性认领为 CONSUMED_NO_RETRY。实际终点tick/cursor=10，credit=12527。原生实际验收仍有效，未重跑。A扩展仅追加 [ABSENT,26126,26126,65] × 2，rows/H 不变，形成异于旧终点的实验身份（非同一自然历史延长）。

绑定A程序SHA256 `38c259f89ae3e2e79f14f58ec5895a7feaa1257c9e11fd152e3435e560ad4e98`（blob `a22fac25ab2ac16d54b96820d4c8b3d71d120b78`）；A结果SHA256 `4ab5822ee64332d00d0e27905fe906abde03ecd5a769d264f7ae503987dbf286`（blob `f8e322b6659511f2d0fbb7c70755017230cafe62`）。A程序两个 PYTHONHASHSEED=17/314 输出与远端逐字节一致。

## AUD-998 独立冻结关系模型复算：通过（有限域）
不调用A分析函数；复用冻结物理 input_one/age_one/gate_one/derive，独立实现真实GET集合、资格筛选、冲突解析、拒绝、提交、H更新和成本公式。运行守卫未调用原生转换入口（0 forbidden calls）；辅助函数计数各48次INPUT/AGE/GATE及1104次derive含两臂。独立得到两臂16/16阶段及256/256阶段字段一致；基线起点加8个边界摘要及检查点哈希9/9一致（起点完整image也一致），另重建8个切除臂边界；两臂共18个含起点的完整image均经restore→checkpoint逐字节验证。每臂8/8 COMMIT/Q/预算满足；基线rows+H含起点9个互异。阶段成本 [40704,46975,47274,47480,41336,47077,47530,47325]。

扩展起点 digest `fc1bee48bc02d63a0cd9e444bf428dcbfb1838c7e3e13400ddd71d3fe932aaa3`；checkpoint SHA256 `7df37f7ceb464e557e1bc0b7de05e27387d6ebe29963d981c08a9aa57a38a743`。纯预测终点 tick/cursor=18、credit=5923，digest `a89ded89520519b3cb2c845cf9e3bc9b06156c8734d3aeb13471db819928c0a3`；checkpoint SHA256 `0edcfad8b2095ea23f47004bb0abebff19fa1360a0520519df1ff4d6c1c9d2bb`。不是实际机器返回；现有证据仅限该固定有限窗。

## AUD-999 COMMIT不等于全部关系通过：A文字须纠正
两臂各阶段 blocked keys=[0,0,5,2,2,3,4,3]（19键-阶段记录）；rejected relations=[0,0,17,11,11,11,12,7]（69次关系拒绝）。原因含非材料、非三态冲突。A结果本身有blocked_keys，A裁决“无blocked记录”与之矛盾。拒绝是冻结组合语义而非机器失败；保留COMMIT和拒绝的分账。关系层材料发生变化的阶段为0,1,2,3,7，共7个阶段×材料坐标变化，阶段4–6无关系层材料变值。

## AUD-1000 生产归因纠正：旧4、新4（记录数）
A以INPUT前X作为单关系材料实现比较基准；正确比较应为INPUT/AGE/GATE后关系提交前G和提交后Y，并要求提交关系写值与Y一致。绝对坐标为(row, field)，阶段从0计。
- 旧exact共4条：s0 actor1 addr48 (0,9) 2→0；s2 actor1 addr48 (0,9) 2→0、actor2 addr48 (0,12) 0→1；s3 actor1 addr48 (0,9) 1→0。A漏计后两条。旧机制宽字符输入后局部有效是阳性。
- 新关系实现变值4条（不是6）：s1 actor1 addr36 (1,9) 1→0、actor2 addr36 (2,12) 0→1；s7 actor1 addr20和36均写(1,9) 1→0。A误计s1 actor0 addr36、s7 actor2 addr48，实际为同值；s1 actor1真实始值也非A记录的2。新4条对应3个阶段×坐标结果，其中s7两关系冗余：单切任一不损失材料结果，共切才失去该输出；s1两条在同一前像的单切均失去相应局部输出。
- 四个新生产map身份在已归档10拍的offer及前序设计阶段中未出现；四者的程序字均在INPUT阶段发生变化，AGE/GATE未再改变字。只能说在该外部输入探针下出现不同生产身份，不能据此证明其由机器历史生产、形成稳定新组织或继承旧机制。

## AUD-1001 因果保持与真正消费：A的下游链结论未过
旧exact全程持续切除相对于基线8/8状态不同，但不同前史不等于该拍旧机制正贡献。以相同G/H、相同阶段、相同其他候选，仅切精确actor/address/kind/word/writes身份，旧集合的材料结果差异仅在s0/2/3；s4仅H差异；s1/5/6/7无状态差异。此为同一前像的局部反事实模型，未执行原生机器。
A称两条真实读者消费边（s0→1、s2→3），实际是坐标重叠与阶段级其他输出共现。逐个读者查GET的值、持续保留及其自身材料生产：
- s0→1：旧产值(0,9)=0，s1 actor0 addr36和actor1 addr12实际GET=2，两者无自身材料变值。
- s2→3：actor1 addr48读(0,9)=1而非前拍产品0，虽写0，值身份已断；actor2 addr48读(0,12)=1值保留，但自身同值写无新材料变值。
- 共4个邻接读者，满足产品值持续保留且真实读者自身材料实现变化者0/4，单切必要者0。进一步对全8阶段窗全部先产后读且读者自身变值的5个候选（包括非邻接）逐相检查INPUT、AGE、GATE、关系输出，持续值身份边0/5，必要消费链0。此否定的是本窗该严格材料值传递谓词，不是否定一切间接/H因果路径或未来可能性。相同坐标不等于相同产品；H差异、状态互异不等于生产机制积累。

## AUD-1002 科学边界与下一步建议
实际原生10拍有限能力保持；新增科学增量是一个可计算且能定位失败环节的宽字符扩展反事实预测、旧功能在三阶段的局部因果贡献、外部输入关联的新map局部生产/冗余，以及本窗严格产品下游消费链的阴性证据。不是新增原生能力、自然组织或谱系，不是S9b/Stage9递归积累，更不是Stage10开放演化。GAP13/U10/Φ仍OPEN。维持固定元法则、内容即规则、最小单元及完整宽字符、开放资源、历史驱动。
建议A先修正归因/拒绝/消费判据和决策。不要为本窗尚不存在的完整链直接预注册确认性原生8拍，避免花预算重复验证已知不足。应从实际终点及完整相位图提取“机器产生材料/可执行关系→跨输入与保持→真实读者必要性→新材料贡献”的可反证条件；将输入供应机制与内部历史产生分账，选择能区分两种来源的同前像负控，以旧贡献保持与新贡献的严格传递为下一科学关口。若仅验收纯模型/原生逐拍一致性，须单独陈明目的、预先锁定完整预测原件、独立复审并取得新一次性明确授权。此前预算已消耗，本审计不签发准入或推断授权。

## 复算与原件
在受审提交仓库根目录，使用 Python 运行：
```sh
PYTHONHASHSEED=17 python -B science/Q-GAP13-5_UH2_CONTINUOUS/verify_jcc1b_next_widechar_independent.py
PYTHONHASHSEED=314 python -B science/Q-GAP13-5_UH2_CONTINUOUS/verify_jcc1b_next_widechar_independent.py
```
两个seed摘要及gzip逐字节一致。归档：
- [独立程序](verify_jcc1b_next_widechar_independent.py) SHA256 `e76d25393f741d0ed2324a9d3135683e1b4fbb28855d6164b5791e371a326518`
- [结果摘要](jcc1b_next_widechar_independent_result.json) SHA256 `735f7299a35a51d0dd427554873fe0399895f6c9892ab81dc20d5a90471020e4`
- [完整阶段/反事实/检查点证据](jcc1b_next_widechar_independent_details.json.gz) gzip SHA256 `45dcb2dc98032329c5713a9d15580c6e689353426ea094b90f2f10ed095b07b2`；解压原JSON SHA256 `65b605fcee45fb65ef7f29abc5a17582756528ff713d01cb6179baeb644aaf8d`。含所有offer/eligible/rejected/committed、相位差分、历史和18个完整预测边界，不能当作原生原件。
