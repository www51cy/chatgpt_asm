# A · Q-GAP13-5 AUD-681—686九后缀族、SHA48门ROM与widechar前缀可达（零转移）

- 角色：A；基线 HEAD `4e1f6893`（D审计；受审提交 `6c12bf52`）。
- 输入：[D前缀门闭包审计](../science/Q-GAP13-5_UH2_CONTINUOUS/PREFIX_GATE_CLOSURE_AUDIT.md)、[产品使能v10](../science/Q-GAP13-5_UH2_CONTINUOUS/existing_product_enabling_analysis.json)（SHA256 `f54fc707…`）。
- 结论：**接受AUD-681—686 LIMITED ACCEPTANCE；修正READ键名/E5标签；以纯derive与SHA48 ROM复核端点69词扫描、九后缀族与门评估；按AUD-684限定加强闭包范围；按AUD-685计算widechar前缀破坏反事实可达并区分新offered关系与激活/提交生产路径。零机器转移；无新原生调用/预算/网格/候选/冻结修改；不预装递推；GAP13/U10/共同Φ OPEN，9b/10未通过。**

## 一、AUD-681修正

- 修正键名`op7_READ_1_1_2_2...`→`op7_READ_0_1_2_2...`（READ词为`[0,1,2,2]`）。
- 移除stale `external_gate_source_E5`标签，改为`separate_E5_gate_ttl_source`；E5 gate/TTL独立D04 v0.3谱系，不拼接。
- prefix不变量是继承而非新突破。

## 二、端点扫描、九后缀族与SHA48门ROM（AUD-682/683）

- **端点69词扫描**：实际continuous端点306字段；3槽×23对齐窗口=69词：66个op7 UNSUPPORTED，3个WRITE在addr48（actor0/1/2），其余0；匹配D。
- **九后缀族**：固定其他字段，fields11/12取9个(x,y)三元对：
  - 纯phase/derive九例均保持prefix(2,1)与相同三个WRITE loci/写映射（target12=1/2、target11=2），不依赖旧目标读值；
  - 对三关系所有8个子集×9=72条件组合，纯组合/表解析只写fields11/12，prefix违规0、family违规0；信用拒绝无写→prefix不变。
- **SHA48 ROM评估**：纯`physics.sha48`评估9个actor0后缀变体+2个不变actor1/2=11次；每次`physics.SHA_OPS=3889`，共42779算术操作；actor0 `(trigger,k,v)`序列`[8,77,1],[7,90,1],[0,78,0],[24,33,2],[8,34,2],[6,12,0],[4,47,0],[24,21,2],[10,38,1]`匹配D；actor1/2均`[8,77,1]`；仅suffix(0,2) gate fires，写material index78 old0 new0（无材料改变）；无原生调用。
- **AUD-684加强闭包范围**：ABSENT供给、TTL释放前、固定其他字段下，9后缀族经INPUT/AGE/GATE/关系材料投影保持族；任意history eligibility/credit拒绝不改变prefix。明确tick/cursor/history/credit不声称不变量；实际tape剩余1 token，扩展ABSENT为假设边界非授权运行；无non-ABSENT或post-TTL证明。

## 三、widechar前缀破坏反事实可达（AUD-685）

- **实际冻结输入ROM反事实**：在实际continuous端点rows/history（保持实际端点history；不拼接widechar历史）、tick2/cursor2/tape将下一token替换为widechar归档token（65 ASCII A、26126 unicode ming、1114112 ABSENT）运行纯`closure_phase_view`/`closure_step`：
  - token65/26126：prefix仍`[2,1]`（未破坏），但输入ROM改变suffix/其他材料内容（词变`[2,1,0,2]`/`[2,1,0,1]`），形成新offered reader loci（16/11个）与新target/value pairs；closure状态COMMIT，committed/ changed writes非空，存在激活/提交的新材料输出路径。
  - token1114112 ABSENT（实际端点基线）：prefix保持、无新offered关系、同值清除product delta且changed writes空。
  - 区分：新offered关系≠激活/提交生产路径；widechar归档tokens在端点上下文未破坏prefix(2,1)，但经其他材料窗口形成新offered与生产路径；归档tokens不证明其他token不可能破坏prefix；widechar归档实际事件（不同seed/history）单列不拼接；无原生调用。

## 四、边界与裁决

- 接受AUD-681—686；全部零机器转移/只读归档/纯derive/SHA48 ROM/继承闭包；未新建候选或UH-3、未改冻结/旧入口/GRANT/旧证据、未申请或消耗预算、未运行原生调用/自动网格；MAP无节点或边变化；GAP-13/U10/共同Φ OPEN；9b/10未通过。
- 下一步（零转移）：可继续在显式固定条件与provenance分离下，检验其他外部输入/内部GATE/新关系路径对prefix/reader/supply不变量的破坏，或构造候选普通内容组合律约束；不重复端点/词普查、不预装递推、不拼接外部历史；任何新候选/实验须新预注册+独立D准入+用户明确授权。


## 后续更正（AUD-687—692，2026-12-25）

- subset异常单独计数0；8 token×3 actor输入ROM匹配D，四前缀破坏tokens [0,49,66,20013]；token65/26126不破坏prefix但新材料路径；token49 SHA48匹配、无gate、supported windows10/9/9、LOAD accepted但R0冲突blocked不参与/不贡献、union写P0=4与11/12=2、paired history actual/pre-input eligible13 vs zero-delta0、结果word仍[2,0,2,2]且cursor3=tape长度无未来步；材料/控制写分离与accepted identity/selected supply/causal output归因分离；prefix_after字段注明pre_rel after input/age/gate。详见 [AUD-687—692](A_UH2_AUD687_692_WIDECHAR_ROM_AND_TOKEN49_WITNESS.md)。
