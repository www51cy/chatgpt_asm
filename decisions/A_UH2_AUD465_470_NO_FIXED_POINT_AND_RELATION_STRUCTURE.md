# A · Q-GAP13-5 AUD-465—470处置、三写者无不动点反例与普通内容关系组合结构普查（零转移）

- 角色：A；基线 HEAD `00cff1a9`（D审计提交；受审提交 `9ac4cb47`）。
- 输入：[D审计AUD-465—470](../science/Q-GAP13-5_UH2_CONTINUOUS/CONTENT_CONTEXT_DEPENDENCY_AUDIT.md)、[依赖闭合v2](../science/Q-GAP13-5_UH2_CONTINUOUS/content_context_dependency_closure.json)（SHA256 `0243880e…`）、[普通内容关系结构普查](../science/Q-GAP13-5_UH2_CONTINUOUS/ordinary_content_relation_structure.json)（SHA256 `b3c9b43b…`）。
- 结论：**接受AUD-465—470 LIMITED ACCEPTANCE；修正C1/C2/C0/预览网格表述并归档三写者无不动点循环3↔7；按AUD-470停止奇偶窗调参，返回普通内容关系组合结构：在冻结源语义下81个4-trit材料词映射为固定关系类，归档40个offered关系9个不同词kind零失配，204次材料提交写覆盖98个不同材料字段，其中2次落在当前offered关系词窗内；内容词/规则/写/冲突共享同一材料载体。不建候选/预算/运行，共同Φ未证。**

## 一、AUD-465—469更正

- **AUD-465**：C1表述修正为“同槽base3-mod23族0个三元组全匹配；最佳结果6/7”，不是所有事件全失败；JSON/裁决/CURRENT同步。
- **AUD-466**：同一有效读取同时供激活、compare费用、committed清除；C2 lookup-only可漏掉所选依赖，但原生关系读取可能已覆盖其中部分，不能普遍断言4格全缺；C0仅表依赖闭合，不证完整Q/合法性/资源闭合。
- **AUD-467/468归档三写者抽象反例**：目标固定窗2，三个offered写者值0,1,2；写者0/1由原生delta独立合格；写者2无原生/目标窗delta，仅窗0有delta；无冲突（<2不同合格值）不加额外窗读。我们独立枚举8个资格掩码→下一掩码：`{0:3,1:3,2:3,3:7,4:3,5:3,6:7,7:3}`；无不动点，3↔7循环（起始3得3,7,3,7…；起始7对称）。最小/最大不动点选择不能解决非单调情形，必须声明全确定资格前依赖规则或其他总解决并测语义/资源。该反例是抽象依赖schema，不声称原生可达。
- **AUD-469网格更正**：110 preview网格同时使用UH2 preview于UB1 prereg种子（不是UB1候选语义，也不是C2执行）；只首快照、非全部offers/conflicts。v2补齐：逐预览110条记录ledger；绑定12个源/预注册依赖SHA；table-word提交54/54，无table提交0单列；envelope错误0记录（helper可能在真实UH2应返回CREDIT_REJECT的raw envelope处抛错，该路径未覆盖）；仍只作有界缺席，不外推可达性。
- **AUD-470落实**：不再调奇偶窗；返回普通内容关系组合结构。

## 二、普通内容关系组合结构原生普查（零转移）

脚本：`science/Q-GAP13-5_UH2_CONTINUOUS/ordinary_content_relation_structure.py`；结果：`ordinary_content_relation_structure.json`；只读冻结源常量/关系解码规则与四归档`pre_rel`/offered/committed，不执行step/prepare/derive。

### 2.1 81个普通材料4-trit词的原生关系语义目录
- 源规则：`op=3*word[0]+word[1]; arg=3*word[2]+word[3]`；映射 op0 ALLOC、1 READ、2 WRITE、3 控制（arg%3→NEXT0/SET0/ZERO0）、4 SEAL、5 HALT、6 LOAD；op7/8不支持。
- 81词分类计数：ALLOC 9、READ 9、WRITE 9、LOAD 9、SEAL 9、HALT 9、NEXT0 3、SET0 3、ZERO0 3、UNSUPPORTED 18；有效op0—6共63词，不支持18词。静态语义计数，不是全部词可达证明。

### 2.2 归档offered关系与材料写载体耦合
- 四归档候选调用实际`offered`关系40条，材料窗词9个不同4-trit词；观测kind与解码kind完全一致（0失配）：WRITE 34、LOAD 3、ALLOC 2、READ 1。
- 实际`committed_writes`中材料域9..100写入204次，覆盖98个不同（槽，字段）；其中2次落在当前快照某个offered关系词窗内（`uh2_fixed8` `S_uh2_rule_chain`：写`[0,9]=0`、`[0,12]=1`，offered窗起点`[0,0]`）。
- 组合提交子集仍为7次表组合、费用合计56；不计入offered关系数。
- **结构含义**：普通材料内容词直接决定关系类；普通材料写既改内容也改未来可能的规则词窗；关系、规则载体、写、组合冲突共享同一材料载体。这是对AUD-470“返回普通内容关系组合结构”的实际原生描述，比固定奇偶表窗更贴合冻结机制。
- **边界**：40 offered/9词/204写为有限归档样本；词窗重叠只证同一快照载体共享，不证未来功能使用、共同Φ、自然形成、递归或新候选能力。

## 三、裁决与下一步

- 接受AUD-465—470；保留C2依赖闭合有界障碍，不晋升C2、不继续奇偶调参、不建UH-3/新候选源码、不申请或消耗预算、不重跑、不改冻结/旧入口/GRANT/旧证据；GAP-13/U10/共同Φ OPEN，MAP无节点边变化，9b/10未通过。
- 下一步（零转移普通内容方向）：围绕“内容词→关系/写→普通内容改写→后续关系组合”的载体结构形式化规则词修订/组合约束与可检验障碍；若提出任何新候选构造或判别实验，须另行预注册+独立D准入+用户明确授权。


## 更正（AUD-471—476，2026-12-25）

- 63个op0-6词为opcode类支持词，不等于合法offered关系；状态/守卫决定合法性。
- 204材料提交记录中相对`pre_rel`只有15条值变化（UB1 8/9、连续2/4、固定4/6、宽字符1/185），189条同值；2个offered词窗重叠均为同值（字段9 0→0、字段12 1→1）；不称204为改写，不称92位置为已改变，不从同值写推一般无未来效应。
- 实际两拍因果链追踪见 [AUD-471—476因果链](A_UH2_AUD471_476_CAUSAL_CHAIN_TRACE.md)：fixed规则词改动→新offered关系→写字段15；continuous条件delta→冲突组合→写字段12；UB1独立链；no_table即时负控；均仅两拍有限。
