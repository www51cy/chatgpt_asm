# A · Q-GAP13-5 AUD-985—990 全态预测、宽字符绝对坐标纠偏与 JCC1b 单次原生预注册（零转移）

- 角色：A；基线 HEAD `493cab6e`（D v60审计；受审 `6fcc4172`）。
- 输入：[D v60审计](../science/Q-GAP13-5_UH2_CONTINUOUS/JCC1_V60_NATIVE_PRESTART_AND_COORDINATE_AUDIT.md)、[D全态预测结果](../science/Q-GAP13-5_UH2_CONTINUOUS/jcc1_v60_independent_result.json)、[产品使能v61](../science/Q-GAP13-5_UH2_CONTINUOUS/existing_product_enabling_analysis.json)（SHA256 `c96cfcd32783a84ccb4fded4df0c265a75677bd2535329cffce6c14ac9be46dc`）。
- 结论：**LIMITED ACCEPTANCE；接受D对v60完整构造checkpoint与两条10阶段条件预测验证、读者/最小性修复；纠正宽字符绝对坐标（M=9），重算并记录W8 4/4变化、W12 3/4变化；加入单相位非ABSENT输入诊断与22边界完整预测链（端点与D一致）；`value_rescue`用词替代sham；新增JCC1b单次原生验收预注册与锁定dormant runner（未执行、无授权文件/claim/原生转移）。原生运行仍未获D准入/用户授权；零原生转移；无预算/冻结修改；GAP13/U10/Φ OPEN，9b/10未通过。**

## 一、AUD-985—986 复现与读者/最小性保持

- 继承接受JCC-1/JCC-1b有限生产/再消费阳性；baseline stage-cooccurrence8、reader-local7、单reader切loss6保持；late cuts/period2/8子集最小性反证/W4 syncH小见证保持。
- `equal_value_sham`更名为`value_rescue`：其为预装旧产物值的有值救援，不是等值/同态sham；old_cut对照与rescued full chain分别记录；无单独修补轮。

## 二、AUD-988 完整边界预测链（静态，不调用原生转移）

按冻结源码静态边界公式，用World/HistoryWorld/UH2World构造函数+checkpoint_uh2/restore_uh2为JCC1/JCC1b各10阶段构建11个完整边界image（22个全部合法、restore digest匹配、无native step/_successor调用）：
- JCC1三块：成本序列 `[40717,40730,40726,40713,40704,40721,40704,40721,40704,40721]`；终点(tick,cursor,credit)=(10,10,12527)，world digest `3aa4b4a4b40c1164e6f9e7f5f96675656f0ffe9af7dc0cd11a37b95476580976`，envelope SHA `d1868a1345dddf8067b2b4f44cbd606d00497144b43326d39ee853e54817c03c`；与D独立结果精确一致。
- JCC1b W4 syncH：成本 `[40704,40717,40717,40717,40717,40713,40704,40721,40704,40721]`；终点(10,10,12527)，world digest `c1d9a071179df9763dda5b753c4a6fcb495c5826981c6426acbcd231de9aee3f`，envelope SHA `c83874dd161d4fcb70e74d0b717b83fcd5aa5d4355d4a593ad15c98994472675`；与D精确一致。
- 每个边界完整image与digest均不同；row/H周期不等完整世界周期；第10拍后tape耗尽为静态EOF边界，未调用第11拍。以上是条件数学预测，不是原生事件/机器结果；原生验收必须逐拍验证精确边界。

## 三、AUD-989 宽字符绝对坐标纠偏

D确认event `input_changes`第二列为相对内容区offset，绝对field需加M=9。撤回此前“W8仅46/47变化、W12无变化”：
- W8（Ming U+660E token26126）绝对fields45–48全部4/4变化：`(0,45)2→0,(0,46)1→2,(0,47)0→2,(0,48)0→1`；
- W12（ASCII A token65）绝对fields49–52有3/4变化：`(0,50)1→2,(0,51)0→2,(0,52)0→2`，field49不变。
- 该修正加强归档宽字符物质路径，但JCC1/JCC1b词块为外部复制位置，不是输入自然生成JCC组织。
- 单相位非ABSENT输入诊断（仅frozen input_one，无AGE/GATE/关系）：JCC1 Ming71/ASCII72材料格变化；JCC1b Ming68/ASCII72；均非input identity。故ABSENT 10×窗口identity不能推广到真实宽字符持续输入；不执行后续相位、不声称周期失败/保持；未来宽字符实验另立预注册。

## 四、AUD-990 JCC1b 单次原生验收预注册（未授权、未运行）

- 预注册文件：`science/Q-GAP13-5_UH2_CONTINUOUS/jcc1b_native_acceptance_prereg_v1.json` SHA256 `a8f8931efb433964820ff20f2b0e349f14488ba2c50724b6923deccd6e25415f`。
- 锁定runner：`science/Q-GAP13-5_UH2_CONTINUOUS/run_jcc1b_native_acceptance.py` SHA256 `7e6f4655a54fff67d3abe1242e8614444aa94c6121db356001ac926947b54f6d`（dormant；仅--execute-after-d-admission+D文件+用户授权文件且全部hash/宿主/初始checkpoint检查通过才atomic创建claim；否则拒绝）。
- 候选JCC1b W4 syncH；初始checkpoint取D验证原件 `jcc1b_absent10_prestart_d_verified.json` SHA `fff0cbbebb4e21215834e157f62e832a5b72379dc982a340bea12fefa8b95681`，world digest `397143baa2b3cf51476d8dbbdc7b98353e5f3cca37caa197a8040c0f8c15cad3`，schema `U1-R-G1-UH2/v1`，candidate `U1-R-UH-2`，profile unified，tick0,cursor0,credit53248,tape10×ABSENT。
- 窗口：10次原生转移，one-shot、no-retry；预注册11个边界完整image/digest/cost/终点；任何status/cost/边界digest/image/input-age-gate/终点偏差即FAIL停止不重跑，不扩预算。宿主锁定 `d282-run`/Linux/`/usr/bin/python3`/3.13.5；冻结U1-R源码/ROM及分析文件hash全部列入prereg。
- 当前无D admission文件、无用户授权文件、无one-shot claim、无结果文件；本轮未执行runner、未调用原生step/prepare/advance、未消耗任何原生转移/预算；runner仅通过py_compile静态编译检查。必须由独立D复审准入并由用户明确授权后才可启动；本次不是运行准入。
- 宽字符持续输入使用另行完整合法输入构造的独立未来实验，不以本次10×ABSENT替代。

## 五、边界

- 全部新增为关系阶段/静态checkpoint构造/数学预测与dormant runner预注册；零原生转移、无冻结物理/旧证据/预算修改；MAP保持v0.6 DRAFT不例行修订。
- JCC1/JCC1b仅有限构造周期再消费；无自然起源、内源形成、递归机制积累或整机能力升阶；GAP13/U10/共同Φ OPEN，9b/10未通过。
