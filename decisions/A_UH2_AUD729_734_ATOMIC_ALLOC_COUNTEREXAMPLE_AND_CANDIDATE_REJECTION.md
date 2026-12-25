# A · Q-GAP13-5 AUD-729—734 epoch确认、原子ALLOC反例与候选拒绝（零转移）

- 角色：A；基线 HEAD `6a072035`（D审计；受审提交 `596c5db6`）。
- 输入：[D CTX-CAP候选审计](../science/Q-GAP13-5_UH2_CONTINUOUS/CTX_CAP_CANDIDATE_AUDIT.md)、[产品使能v18](../science/Q-GAP13-5_UH2_CONTINUOUS/existing_product_enabling_analysis.json)（SHA256 `cffa6851…`）。
- 结论：**接受AUD-729—734 LIMITED ACCEPTANCE；确认D729 epoch算术修正（A13/B8）；记录CAND-CTX-CAP-1在11个现有maps上无判别；构造合法原子ALLOC反例证明per-key union产生非法unfinished owner且候选Q检测后仍返回union/清history；拒绝per-key候选准入，返回context formation与bounded scanning结构瓶颈方向。零机器转移；无新原生调用/预算/网格/冻结修改；不扩展P0；GAP13/U10/共同Φ OPEN，9b/10未通过。**

## 一、AUD-729 epoch/C确认

- D729确认A七快照epoch counts总13、B总8；D AUD725 archive A total10为算术错误，已撤回；D独立检查四后继map中explicit epoch reads=2。脚本/文档note已更新为A13/B8。
- C scope/cost契约与A/B/C负控关闭确认。

## 二、AUD-730候选无判别

- 四后继maps：各3个R0冲突key；零eligible关系同时有blocked与unblocked写；unions为空/`[P0=4,field12=1]`/`[P0=5,field13=1]`/`[field13=1]`；七report cases无非材料冲突。
- 11 maps均不区分per-key规则；无demonstrated capability gain或scan/credit saving；token49单写LOAD冲突不能由per-key drop挽救。
- 已记录candidate findings：seven no nonmaterial conflicts；four three R0 keys each；zero mixed blocked/unblocked；no gain/saving；token49 single-write conflict not rescued。

## 三、AUD-731—733原子ALLOC反例与候选拒绝

- **合法关系阶段快照**：两个live epoch1 parents零材料、slot2 free epoch0、tick0；st.legal=true；历史支持actor0/1 field9=1 vs current0。
- **derive结果**：46关系=23窗口×2 parents全ALLOC重复bundle；2个唯一write bundles，每个103写；both eligible conditional；唯一冲突`(2,6) PARENT values513/515`。
- **per-key候选**：union103 keys；both CHILD=517；slot2 E1 S1 PARENT0非法unfinished owner；rows_out_legal=false；候选Q检测无效但仍返回union并clears history；无rejection semantics。
- **native whole-writer**：blocked key`[2,6]`；participating0；union空；rows legal=true；cleared空；history不变。
- **原子依赖组（native语义）**：ALLOC child row102+own CHILD原子bundle；SEAL child S2+BORN with guard原子；HALT free/S3 with child status guard原子；WRITE status3 p≥48 old≠v cell+S2+FAULT原子。
- **候选缺失语义**：nonternary/HOLE表拒绝、stale read验证、raw credit预检、Q/CREDIT拒绝时原子history、原子bundle拒绝语义。
- **裁决**：无有用partial-commit判别见证；per-key候选拒绝准入（status `REJECTED_PER_KEY_IDEA_NOT_ADMITTED`）；不扩展P0，不申请原生运行。
- **下一步方向**：返回context formation与bounded scanning结构瓶颈（非更多局部P0/任意删除）；任何新候选须显式state/formation/consumption/history/cost law、原子依赖、Q/credit拒绝与history闭合、capability regression及D预准入+用户授权。

## 四、边界

- 接受AUD-729—734；全部零机器转移/只读归档/纯函数/构造数学快照；未新建候选或UH-3、未改冻结/旧入口/GRANT/旧证据、未申请或消耗预算、未运行原生调用/自动网格；MAP无节点或边变化；GAP-13/U10/共同Φ OPEN；9b/10未通过。


## 后续更正（AUD-735—740，2026-12-25）

- 候选拒绝保持，无普适不可能性；ALLOC原生比较器改为仅2个eligible address0关系；native保留两delta、候选清两delta；ALLOC费用reads109/compare5060/base33120/requested39068 credit内Q非法；扫描23vs11 reservation差9216；46 offers两组各23 distinct read windows，dedup失activation provenance，成员特异clearing；有界精确因子化7+4回归全等A、无持久索引/无cost saving/GATE-AGE需重算、仅工程等价无新物理能力。详见 [AUD-735—740](A_UH2_AUD735_740_ALLOC_ACCOUNTING_AND_BOUNDED_FACTORIZATION.md)。
