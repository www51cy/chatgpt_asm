# A · Q-GAP13-5 AUD-675—680局部内容结构、空写/无关系分离与前缀可达不变量（零转移）

- 角色：A；基线 HEAD `6dd8b7a1`（D审计；受审提交 `355ab21e`）。
- 输入：[D局部内容结构审计](../science/Q-GAP13-5_UH2_CONTINUOUS/LOCAL_CONTENT_STRUCTURE_AUDIT.md)、[产品使能v9](../science/Q-GAP13-5_UH2_CONTINUOUS/existing_product_enabling_analysis.json)（SHA256 `b0c8a5b7…`）、[有限闭包](../science/Q-GAP13-5_UH2_CONTINUOUS/bounded_finite_closure.py)（SHA256 `79dadf63…`；输出JSON保持`34465734…`）。
- 结论：**接受AUD-675—680 LIMITED ACCEPTANCE；按AUD-676/677/678纠正局部枚举分类（分离空写ALLOC/无关系/新pair/既有pair）、READ/LOAD比较、门事件内部物理归属、Q直接检查与pair/coordinate区别；按AUD-679派生prefix(2,1)关系步不变量及可能破坏来源。零机器转移；无新原生调用/预算/网格/候选/冻结修改；不预装递推；GAP13/U10/共同Φ OPEN，9b/10未通过。**

## 一、AUD-675—678局部内容枚举纠正

- **D独立计数匹配**：以连续端点actor0 controls（S2 P0=3 R0=1 CHILD0，三槽occupied，原生derive语义，固定物理阶段）枚举81个addr0窗口词；A修正后按actor0 addr0新关系（不含持续存在的baseline addr48关系）分类：
  - 36个nonempty新target/value pair（本上下文target fields 4/2/1在baseline11/12外）；
  - 4个nonempty既有target/value pair；
  - 9个empty-write ALLOC关系（offered但永不eligible）；
  - 14个supported instruction但无关系（9 SEAL guard失败、5 even WRITE child不可用）；
  - 18个UNSUPPORTED仅表内容（op7/op8各9）。
- **先前错误**：旧分类把13写成“distinct reader existing targets”，其中9个其实是empty-write ALLOC，不是productive readers；现已拆开并记录ALLOC空写不eligible。
- **其他修正**：
  - 全部81词均有三元冲突表项；63个支持指令词不必然enabled；不支持指令词的table项valid但不必然productive。
  - 40个nonempty offers中6个same-value；new target/value pair不必然等同new target coordinate，本上下文分别记录（36个新pair均为新target coordinate，仅限此上下文，不作一般推论）。
  - new reader locus含word/kind，不是functional identity证明。
  - 局部零delta探针无commit；Q合法性改为直接`st.legal(rows_out)`检查（`closure_probe_q_legal_checked`），不以COMMIT status单独作Q证明。
- **AUD-677 READ/LOAD与门事件**：
  - op7窗口8个单cell修改：READ `[0,1,2,2]`与LOAD `[2,0,2,2]`均offer R0 field4 `1→2`，读坐标集合与R0写映射相同，但read值在fields9/10不同（READ 0/1，LOAD 2/0）；两者均读P0 field2=3与field12=2；op不同（READ op1 vs LOAD op6）。
  - SEAL `[1,1,2,2]` guard失败无关系；其余5个仍UNSUPPORTED仅表内容；2个形成非空新reader+new pair。
  - 记录一个same-value gate event `[0,78,0,0]`发生在词`[2,1,0,2]`，无材料改变。GATE是内部固定content-driven物理，不是external token source；与endogenous relation-produced content区分，而非与一般机器历史区分；E5 gate/TTL独立谱系另列不拼接。

## 二、AUD-679 prefix(2,1)可达不变量与来源分离

- **关系写域**：实际continuous端点offered关系union只写fields11,12；与prefix fields9,10不交。
- **指令约束**：当前窗口`[2,1,2,2]` prefix(2,1)解码op7 UNSUPPORTED；81词中所有prefix(2,1)词均不支持指令，支持指令需要改变field9或10（prefix改变）。
- **不变量**：在不变物理阶段且same offered relations下，任意数量relation-only步只写11/12并保持prefix(2,1)，故addr0 instruction无法通过relation-only步形成；固定纯一步也保持prefix(2,1)，committed fields仅11/12，step后offered完整reader/target/value映射相同。
- **可能破坏来源（分开provenance）**：
  - 外部输入：widechar归档外部token改变同拍内容/offered（3/2 vs0）；外部物理源，不拼接连续端点。
  - 内部固定GATE：同一普通内容也是content-driven GATE输入；当前证据一个same-value gate事件`[0,78,0,0]`无材料/prefix改变，实际端点gates/releases空；若GATE改变材料可能破坏不变量，但当前未观测prefix改变。
  - 新形成关系：当前offered关系只写11/12，无关系写9/10；relation-only路径在当前offered集内不破坏prefix；若prefix先变或形成其他关系则可能。
- **边界**：不变量仅条件于不变物理阶段与same offered relations；不是全局阻塞，不证明其他输入/gate/新关系下无路径；无原生运行授权；不重复任意词枚举。

## 三、裁决与边界

- 接受AUD-675—680；完成局部枚举纠正、READ/LOAD/SEAL与门事件记录、Q直接检查、prefix不变量及来源分离；全部零机器转移/只读归档/纯函数与继承相位闭包；未新建候选或UH-3、未改冻结/旧入口/GRANT/旧证据、未申请或消耗预算、未运行原生调用/自动网格；MAP无节点或边变化；GAP-13/U10/共同Φ OPEN；9b/10未通过。
- 下一步（零转移）：可基于prefix不变量与可能破坏来源（外部输入/内部GATE/新关系）构造更精确的可达性边界或候选普通内容组合律约束，保持显式provenance与固定条件，不重复局部词枚举、不预装递推、不拼接外部证据；任何新候选/实验须新预注册+独立D准入+用户明确授权。


## 后续更正（AUD-681—686，2026-12-25）

- 修READ键名（READ_0_1_2_2）与E5标签；69词扫描66 op7+3 WRITE addr48；九后缀同三写映射、72子集无prefix/family违规；SHA48 ROM 11×3889=42779操作，trigger序列匹配，仅02 gate fires同值无材料改变；加强ABSENT/TTL前闭包范围（tick/cursor/history/credit不称不变量，扩展ABSENT假设非授权）；widechar实际输入ROM反事实：token65/26126在端点上下文不破坏prefix但形成新offered关系与激活/提交生产路径，ABSENT基线无新关系；归档tokens不证其他token不可能；不拼接历史。详见 [AUD-681—686](A_UH2_AUD681_686_GATE_ROM_NINE_SUFFIX_AND_WIDECHAR_PREFIX.md)。
