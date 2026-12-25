# A · Q-GAP13-5 AUD-669—674支持/供给分离、外部停止条件与普通内容角色约束（零转移）

- 角色：A；基线 HEAD `ab2155b5`（D审计；受审提交 `65338893`）。
- 输入：[D端点相位闭包审计](../science/Q-GAP13-5_UH2_CONTINUOUS/ENDPOINT_PHASE_CLOSURE_AUDIT.md)、[产品使能v8](../science/Q-GAP13-5_UH2_CONTINUOUS/existing_product_enabling_analysis.json)（SHA256 `54d7b90a…`）、[有限闭包](../science/Q-GAP13-5_UH2_CONTINUOUS/bounded_finite_closure.py)（hook+phase view SHA256 `79dadf63…`；输出JSON保持`34465734…`）。
- 结论：**接受AUD-669—674 LIMITED ACCEPTANCE；修正端点一步分析的支持/供给区分、完整reader/target/value映射、pre_rel写比较与外部停止条件；开展AUD-673普通内容双重角色（指令/冲突表）与合法局部材料修改结构约束分析。零机器转移；无新原生调用/预算/网格/候选/冻结修改；不预装递推；GAP13/U10/共同Φ OPEN，9b/10未通过。**

## 一、AUD-669—671确认与停止条件修正

- D独立重算fixed/continuous端点tick2/cursor2/tape3 ABSENT、delta fixed15/continuous12；不变pre_rel/offered下effective support fixed仅actor0 addr0写15=2、continuous三关系offers12=1/2与11=2、窗口`[2,1,2,2]`index2=2；均同值清唯一delta→空历史差；与报告投影一致。
- **停止条件修正**：EOF/tick bound是外部停止条件，不是结构阻塞；端点剩余一个token意味着无论组织如何最多只能再走一步；step后空delta在不变物理阶段下是局部静止，不是全局吸收。报告/字段/约束改称external stopping conditions，移除structural obstruction表述。

## 二、AUD-672支持与供给分离及完整映射修正

- **fixed product15**：下一纯闭包step有效支持来自actor0 addr0旧目标读/窗口（declared read含field15，且field15为写目标）；写值2由R0 field[0,4]读值2匹配（D指出R0 supplies2），不是product15提供写值；`direct_supply_reader_of_product15_proven=false`。
- **continuous product12**：product12是目标窗口activation support（三关系有效窗口含12），但冲突表选中index2来源为field11值2（窗口`[2,1,2,2]`index2对应field11），不是product12；`direct_supply_reader_of_product12_proven=false`。
- **完整映射比较**：不再只比reader地址或committed targets子集。用继承纯closure的只读`phase_relation_view`取得下一step完整offered关系，比较：
  - 完整reader loci集合（actor/address/kind/word/read coordinates）与端点offered相等；
  - offered target/value映射与端点完全相等；read value差异仅fixed field15与continuous field12的0→2；
  - committed targets/values全在端点offered target/value映射内；`new_supply_path_proven=false`；committed targets子集仅作为较弱性质记录，不再单独证明无新目标。
- **pre_rel写比较**：changed_material_writes改对pre_rel rows比较；因token ABSENT且gates/releases空，纯物理阶段后rows等于端点rows（phase view匹配closure event）；记录`changed_writes_compared_to_pre_rel=true`，避免phase效应混淆泛化。
- **EC4**：不再字面True；由widechar外部物理源、US1/UH2不同律、E5 README哈希与no_machine_transition联合派生。
- **hook**：`bounded_finite_closure.py`仅添加只读`phase_relation_view`及可选hook暴露；正常脚本输出JSON哈希仍`34465734…`逐字节不变；新脚本哈希`79dadf63…`记录manifest。

## 三、普通内容双重角色与局部材料修改结构约束（AUD-673）

- **同一普通内容作为指令与冲突表（81三元四格全域）**：
  - 全部81个三元4-cell词均有三元冲突表项；支持指令词63，UNSUPPORTED词18（op7九个、op8九个），所有18个不支持指令词仍有三元表项。
  - 实际op7窗口`[2,1,2,2]`：解码op7 UNSUPPORTED（arg8），但作为冲突表四索引结果`[2,1,2,2]`，index2（冲突值{1,2}）返回2。即同一内容无读者指令能力仍可供给冲突输出；表项来源是窗口cell而非独立新读者。
- **局部材料修改结构特征（显式固定边界）**：
  - 在continuous实际端点上下文、tick2/cursor2/tape3 ABSENT，构造零delta（history=修改后rows）一步纯closure探针；所有修改为构造结构可能性，不是归档可达状态、不是原生运行、不是内生产物形成。
  - 81个局部窗口内容全部合法：36个结构上形成distinct reader+新supply target；13个形成distinct reader但既有targets；14个支持指令但无distinct新reader/supply；18个UNSUPPORTED仅表内容。此上下文中无gate phase改变内容词（外部gate/输入源另列）。
  - 实际op7窗口`[2,1,2,2]`单cell修改8个：2个结构上形成distinct reader+新supply target（`[0,9]2→0`得`[0,1,2,2]` READ；`[0,10]1→0`得`[2,0,2,2]` LOAD，新target值`[0,4]=2`），1个支持指令但无distinct新reader/supply，5个仍op7 UNSUPPORTED仅表内容。
- **外部输入/gate形成 vs 内生产物形成分离**：
  - 外部输入：widechar归档外部token同拍改变内容/offered（3/2 vs0）；外部gate：探针中gate phase改变内容词单独分类（本上下文0个）及E5 gate/TTL独立D04 v0.3谱系；均不当作内生产物形成。
  - 内生产物形成：fixed/US1 P9&P12形成新读者word与continuous P11改变既有上下文有归档call0产物provenance；局部零delta探针不建立内源可达性，不拼接证据。

## 四、边界与裁决

- 接受AUD-669—674；完成端点支持/供给修正、完整映射与pre_rel比较、外部停止条件、普通内容双重角色与局部修改结构约束；零机器转移；未新建候选或UH-3、未改冻结/旧入口/GRANT/旧证据、未申请或消耗预算、未运行原生调用/自动网格；MAP无节点或边变化；GAP-13/U10/共同Φ OPEN；9b/10未通过。
- 下一步（零转移）：可用上述判别结构约束（同一内容指令/表双重角色、局部修改到distinct reader/supply的类别、外部输入/gate与内源产物分离）检验/约束候选普通内容组合律；保持显式可达边界，不重复端点普查、不预装递推、不拼接外部证据；任何新候选/实验须新预注册+独立D准入+用户明确授权。


## 后续更正（AUD-675—680，2026-12-25）

- 局部81词分类按actor0 addr0新关系重算：36新target/value pair、4既有pair、9空写ALLOC（offered不eligible）、14无关系（9 SEAL、5 even WRITE）、18不支持仅表；6/40非空offer同值；READ/LOAD同读坐标与R0写但read值fields9/10不同；SEAL guard失败；gate事件[0,78,0,0]在[2,1,0,2]同值无材料改变，GATE为内部固定物理非外部源；Q直接st.legal检查；新增prefix(2,1)关系步不变量（写域11/12不交prefix，支持指令需改9/10，外部输入/内部GATE/新关系为可能破坏来源，非全局阻塞）。详见 [AUD-675—680](A_UH2_AUD675_680_LOCAL_STRUCTURE_AND_PREFIX_INVARIANT.md)。
