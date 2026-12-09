# U1 原生生产周期历史功能贡献识别
C；2026-12-09；CURRENT §44；开工HEAD 74551faf5077c482c198c80632816369b7948c25；HANDOFF f9a5f4aabf8355236947e1cbb55266a69fa74cda。已读AGENTS/README/CHARTER/CURRENT/HANDOFF，确认Draft PR1。固定证据树02ed7c380bebcf29f4864d8dbbb5ff2b1b0a3b07，原终点 artifacts/U1_FUTURE_STATE_CLOSURE/reachability_default/checkpoints/checkpoint_s20001.json blob d5beb527fc665bed8d9fc19485e952aeb11670ee，实际获取36222704字符并解码typed dict/list/tuple/set。继承184格表180098b63633b7ecf96557588ea7c1d61553f473、C报告82a40eab162854b9421a515bb2d4ceac173b0392、D审计1b65721c639f7f66f0011bc237d901f89ac2a666、B贡献数学86138522a09f44a37ff4c17cfa3a2cf53913dfb5。原historical-bootstrap-path-b默认profile，capacity3 TTL20000 budget60000 原tape a4ee9d159a0cb83ea632980fe36dae1f8d15d38419dc714af6a65881c3c86948。零机器拍、零恢复、零额外机器fetch、零反事实。未重复原字节散列。

## 实际静态提取
从终点pool_state trace/flow_events按tick/uid筛父0及两个生产窗口[0,8132]、[8133,11586]；copy_checks筛writer=0,recipient=1/2,actual_read=true；blocks按窗口和uid统计；provenance筛父自写及changed；generic_writes筛父程序地址>=48。以旧184格表及soft_events交叉定位跨事务写入。源码实读 _bootstrap/validated_copy_leases.py af88627b210b18614f7db3022916ddf3ad8ecd57、cyclic_construction.py 360cb6d367a1fd0acdb299e8a72c2146eb99d62a、verify_transfer.py 3ec7dd8a3b1e8a1a2c1a232169d377eedf9a756a、local_flow.py a0da124dd492ad2910cdaaba88f25500a2371d2f。继承D已审Pool等守卫。以下FACT为原生记录；INFERRED为依据真实源码的静态关系，不冒充干预因果。

## 1 跨事务数据路径
父0 8126 PC6 READ17（入口reg2，8127 reg0）；8129 PC9 self WRITE17、8131 PC0 child WRITE17完成UID1最后一孔；8132 PC1 SEAL；8133 PC2 ALLOC2；8134 PC3 child WRITE17 reg0、8135 PC4 NEXT ptr17→22，8137 PC6 READ22，8140 PC9自写、8142 PC0子写。8134之前reg未被新READ/LOAD覆盖；boundary_flag=false。UID2地址17全部子写候选（均无同拍soft）：8134=0、9000=1、9003=1、9286=2、9289=2；最终源9281 READ17（184格表）。原寄存器在8137被新来源接管，内容版本在9000首次异值覆盖；不证明此前无间接效果。内容写为INFERRED，原生program provenance不记录这笔内容写。8126读源的完整上游状态律版本UNKNOWN。该数据参与首次填孔，但实际旧功能必要性、对新功能形成的影响、最终生产增益均UNKNOWN。

## 2 真实组织关系图
FACT: 事务1首条actual_read复制检查2642 PC0 ptr66→UID1，源2637 PC6 READ66 value1；406条覆盖44个程序地址，末8090。事务2首条8153 PC0 ptr83→UID2，源8148 PC6 READ83 value0；262条覆盖44地址，末11566。两对validated=(0,1),(0,2)，各44格leases在终点仍有历史记录；checked=1070（全部copy_checks），非持续活性证书。
INFERRED: READ→reg_source→同址程序WRITE→provenance→copy_checks→_instr_loop消费→validated(parent,child)→后续_fetch_code租约→_gate_node拒绝异值写→实际保留的程序→下一次取指/生产。此为真实固定物理下内生形成的事务局部约束，不是外部注入规则。TraceCombined取指观察本身可触发租约；不能当作纯外部日志。active_key只取当前child且pending、release_on_full=true时满填即失活；旧(0,1)不能为新(0,2)直接提供保护。旧记录残留不等于新事务使用旧关系。
FACT: 两事务父0实际blocks分别67、43；第一事务首2693 addr74 0→2，末8117 addr84 0→2；第二事务首8179 addr89 1→2，末11546 addr90 1→0；出生后11587..18669无blocks。8153新关系证据晚于8134旧reg首次填孔，且来自独立的新READ83而非旧READ17；8151同址自写程序不改变值，也非跨节点验证。8179 addr89位于PC10，拒写保留原1110的第二格；反事实可成为1210，未执行该反事实，不能称为功能必要性。
FACT: 第二事务父程序23次已提交程序门写均同值，131次程序自写均changed=0，43次异值保护拒绝。实际PC/op/arg集合恰11种：0:2:0,1:4:4,2:0:2,3:2:0,4:3:2,5:0:6,6:1:0,7:4:4,8:4:3,9:2:1,10:4:3。故父第一次生产形成的程序材料在第二次生产保持相同值并重复表达（事件版本非连续不变）；保护实际参与保持。新关系是在不同child上重建同类约束，不自动成为独立新增功能。旧程序形成链的完整逐字源版本及旧程序对新关系的反事实必要性未认证。
FACT: 0→1 ALLOC0/BIRTH8132；0→2 ALLOC8133/BIRTH11586；满填8131/11585；两出生程序相同；2→3 ALLOC18669无出生。继承D/C：两出生内容差30/48（INFERRED），后继UID1/2均无READ，实际未成功生产；非父0的copy_checks仅25条UID1自写且actual_read=false，无新跨节点validated。11935父写为旧报告守卫推导。不同后继控制表达不证明新增生产功能。

## 3 角色签名筛选（按R5B）
共同背景限定原tape、原默认机器及真实第二事务8133..11586，输出端口为该父实际子代合法填孔/SEAL及后续有效功能，不用累计事件或出生数单独验收。
- A1：第一次形成的程序加工循环，端口READ/WRITE/NEXT/SEAL，形成证据为首胎期间程序从全零到共同出生带；第二事务真实重复表达，有保持的材料与行为证据，源功能因果签名尚未验证。
- A2：旧READ17的寄存器承接，端口8134首次填孔；实际消费者已定位，后续来源及内容覆盖已定位。不是独立规则形成，不能作为新机制。
- B1：第二事务8153触发的新validated/lease约束，端口8179等拒写；确有真实形成和表达，但与第一事务同种关系角色；旧pair已失活，未找到旧关系改变新关系形成的专属端口。旧程序是新复制关系的实际执行背景，但尚不能将旧加工循环和它自己反复触发的固定保护机制计为严格新增角色；未证可分离的共同生产收益或旧历史来源的因果贡献。
- B2：后继不同控制表达/材料内容，不存在已定位的成功后继生产端口；无新跨节点关系。不能以相同程序不同内容或门写差异充当独立功能。
结论：**0个符合§44严格准入的旧新独立角色候选**。有正的实际形成/表达/保持记录，不是因果阴性。对旧程序和新事务保护的联合作用仍可提出科学问题，但现有材料不提供独立新增角色、完整源链与合法可分离干预证明，故不提交四臂执行协议、不要求新恢复或搜索。R6/CEG2仅继承判据，不拼接证据，不重启旧路线。

## 4 边界及交接
FACT/INFERRED/UNKNOWN如上；没有新的自然实验或因果阳性。未穷举所有未来有效状态、全部程序起源或内容前像；未重新核验旧SHA遗留。静态筛选结果仅限本历史和已识别端口，不是全域不存在证明。按§44建议结束该历史候选路线，由A裁决下一次整体机器科研；不自动开启新文字循环。不修改CURRENT/HANDOFF、基座、工程、原始证据、旧报告；不合并PR。科学8阶局部阳性保持、9未通过、10未证；工程组织生成物理未验收。
