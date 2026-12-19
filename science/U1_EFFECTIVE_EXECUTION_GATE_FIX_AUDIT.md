# E6-GATE-FIX §54 — D 独立纯软件审计（2026-12-09）

任务 E6-GATE-FIX；角色 D；交付 READY（审计完成、交 A，非工程 PASS）。**严格准入检查器与前置预算账本整体 FAIL；按 HANDOFF 停止此实现路线，不自动继续纠偏或执行机器。** 受审 HEAD 50a05f1b477f55789fba34bc49c6c5afcc8d185a，AGENTS blob 97b8ade3644153b50f039fc6ab07f6a06d098ca8，CURRENT blob 1538f007d6972862f179f259edab9de737a16d73，HANDOFF blob 5e1e08db9ab8b2a21593538229949e2b45fe417f；README/CHARTER 已读。PR#1 open/draft/未合并且 head 一致。继承 §53 D 00f3e06dccf89099ffa108246dd905351fb379e0。

## 1. 身份、边界与归档
- 实际 A 授权 e13a0551b529debe5b0f9251ea1441647ebf704e（PROTOCOL 写 e13a055b529debe5b0f9251ea1441647ebf704e，精确 ref 查询404；短 e13a055 实际解析为前者，属身份文字纠偏，不改原件）。A→受审2提交，8新增文件（3工程文件、5本任务归档），无冻结物理/旧 E6/管理文件修改。预注册 4aa28fcd46667b358ddcc810f25edb88ac030c96 → 受审1提交仅新增4项结果/日志，代码与协议未变：Git范围 PASS。旧 evidence blob cf4b6869ce857d2695da66191f15d29574ecefbc 保持不变。
- [PROTOCOL](../artifacts/U1_FUTURE_STATE_CLOSURE/effective_execution_gate_fix/PROTOCOL.md) blob d8ac68c4efb0bc8f3d013c4037febd11f5606d4c；[RESULT](../artifacts/U1_FUTURE_STATE_CLOSURE/effective_execution_gate_fix/RESULT.md) blob a511880362d757248b9122f2aefa630fdc90d62c；[日志](../artifacts/U1_FUTURE_STATE_CLOSURE/effective_execution_gate_fix/unit_test.log) blob 7d56a0ac9961fd1f86e02a37cddce1597e38eeb2。4/4 SHA256SUMS 独立重算一致，3新源码 SHA256 独立核对与 RESULT 前缀一致：checker 4a00647759151e6a8e80f8c6082e1dac2453e60dea72d7e6c1145df60334914e；budget 48b7bd12600b9ef34795ace1fa12b0691048768a2f35dd6a6f450b320875dbbf；tests deae23cce8374257737ac40fc389e5ca0dfe5674c66717ba73af60b444e31f61（JS SHA256，abc标准向量自检）。旧包独立解析：无顶层scope、identity、attempts；17 gate 缺 outcome、17 DIRECT 无 direct_source；旧包应拒绝，作者 FAIL 判定方向相符；未独立执行旧包适配器。作者记录39纯单测 OK，非D完整复跑。
- 真实新代码与旧纯decoder无原生引擎导入；测试源码纯Python字典/文件操作。但测试 _find_preimage 循环枚举合成48格前像直至指定trigger（最多5000次，实际前四trit周期81），为纯合成哈希测试、非机器运行/自然前像搜索；§54文字明确零门前像搜索，未明确豁免合成前像枚举，交A裁定该范围，D不复跑该搜索。D本轮零引擎导入、零step/fetch/恢复/输入或门前像搜索；本地 git ls-remote DNS失败，GitHub连接器固定SHA源码读回，将budget_gate.py无损传至本地并以Git blob SHA1复核一致后实际执行。完整39例未复跑；checker反例为实际源码逐分支证明，非Python整套实测。

## 2. 前置预算账本：独立真实纯软件测试
受审 [budget_gate.py](../engineering/interfaces/budget_gate.py) blob 8e8b97db23081cb02de8b8b954f6464a303c8cf7（9151 bytes），本地无损传输后独立重算 Git blob SHA1 与远端完全一致。测试仅临时目录、纯模拟预留，未调用引擎。正常 cap2、两次预留后第三次拒绝，重新实例化读取总数2；另以12个真实独立Python子进程（线程仅作父端并发启动）在同一目录、cap5申请，5成功/7拒绝，PASS（Linux、完整诚实账本、同授权路径）。比作者线程/新实例模拟新增实际跨进程证据。
实测反证如下（均不删除整个授权目录、不绕过reserve；每例独立临时目录）：
1. **结构合法但账本计数损坏 FAIL**。manifest total_cap=2, per_arm_cap={A:2}, fetch_cap=1；先step一次、fetch一次，已用2且fetch1。仅将state JSON中的 used_total/used_arm/used_fetch 清零，保留两条reservations及next_rid，重新构造同一authz同manifest，reserve('fetch','A','3') 竟返回rid3，usage={total:1,arm:{A:1},fetch:1,reservations:3}。这是计数与持久尝试记录矛盾而继续授权，不是OS删除整个目录；违反损坏状态立即拒绝。_read_json只做JSON解析，reserve信任累计字段，未由reservations复算。
2. **固定授权可变 FAIL**。同一manifest cap2，step一次后直接修改实例 g.manifest['total_cap']=100、g.manifest['per_arm_cap']['A']=100，不改磁盘manifest；reserve('step','A',n=10) 获准，usage total11。公开可变manifest为浅拷贝，只在注册时比对fingerprint，不在reserve时重新校验实际授权。因此固定授权与实际限额未绑定。
3. **非法计费种类 FAIL**。fetch_cap=0，reserve('unrecognized','A') 成功，used_fetch=0；未限制kind枚举，无法保证每种真实调用的正确分类与计费（不声称发生真实fetch）。
4. **非法计费量 FAIL**。cap2下 reserve('step','A',n=float('nan')) 成功，随后 reserve('step','A',n=99) 也成功；usage total/arm均nan、reservations=2。n<=0及cap比较对NaN均假，JSON默认允许NaN；没有严格正整数与有限数校验。属于纯软件非法域反例。
5. 静态边界：未对每次reserve核查manifest完整性、缺尝试/计数/ordinal、状态schema及不同实例总数；全新目录可重注册同authz，作者声明整目录删除在承诺外，但未来固定授权入口仍必须绑定唯一可信目录/授权生命周期；不把本模块当任意程序沙箱。manifest没有明确区分step总额与fetch总额/臂实例上限（used_total计两种）；不能替代真实授权合同。非POSIX无锁fallback与断电目录fsync未验收，OPEN。
复算（取固定受审blob，执行下面纯软件代码，不运行旧runner）：
```python
from budget_gate import BudgetGate, BudgetExceeded
import tempfile, pathlib, json
with tempfile.TemporaryDirectory() as d:
    m = {"total_cap":2,"per_arm_cap":{"A":2},"fetch_cap":1}
    g = BudgetGate("id",m,d)
    g.reserve("step","A","1"); g.reserve("fetch","A","2")
    try: g.reserve("step","A","3")
    except BudgetExceeded: pass
    else: raise AssertionError("normal cap failed")
    p=pathlib.Path(d)/"id.state.json"
    s=json.loads(p.read_text())
    s.update(used_total=0,used_arm={},used_fetch=0)
    p.write_text(json.dumps(s))
    g=BudgetGate("id",m,d)
    assert g.reserve("fetch","A","3")==3
    assert g.usage()=={"total":1,"arm":{"A":1},"fetch":1,"reservations":3}
```

## 3. 严格证据检查器：静态独立反证
受审 [effective_execution_gate.py](../engineering/interfaces/effective_execution_gate.py) blob e74fde81419124529d92fd9495b84a00757d934c、[测试](../engineering/interfaces/test_effective_execution_gate.py) blob 359059251f26383cc7b6250bd957c1b6136d33ad。空包、非法非空字、错eff、缺未触发outcome、无attempts等既有直接负例的分支已实质改善，承认新增软件价值；但以下同一合同的必要拒绝条件仍未满足。
- **scope可自行缩减且身份自证 FAIL**：check_scope只拒空dict，非空全False字典得空requires；未知scope名称也无固定合同约束。check_identity只检查五键和hex形式，expected由调用者直接传入，没有与A独立授权、实际manifest/fixture/tape/MRO绑定。以下完整反例从各函数分支可证明 validate_run 返回PASS/admit真：scope通过；identity五键匹配；空slots/gates/streams非required无检查；budget total1等于attempts长度且fetch0；arms0未与实际实例对账、kind无枚举；status_notes空；rollup只有IDENTITY PASS。这不是受控合成正例，而是可任意虚报真实claim。未本地执行此checker，明确为源码逻辑反证：
```python
from effective_execution_gate import validate_run, admit
pins = dict(task_id="E6-GATE-FIX", schema_version="1.0",
            fixture_sha256="0"*64, tape_sha256="0"*64,
            source_manifest_sha256="0"*64)
b = {"scope":{"claim":"full_machine_evidence",
              "requires":{"slots":False,"gate":False,"streams":False}},
     "identity":pins.copy(),
     "budgets":{"total_steps":1,"fetches":0,"arms":0},
     "attempts":[{"attempt_ordinal":1,"kind":"nonsense"}]}
assert admit(validate_run(b,pins)) # 预期应拒，按实际源码必放行
```
- **slot/source FAIL**：CORE仍未包含actual_source_address等真实读取字段；raw_word=None跳过decode，pc/ptr/reg/uid合法域不检验；DIRECT仅要求任意truthy direct_source（未解析指针/原生记录、未逐字段绑定），DERIVED无推导前提也可通过；native_stream非必需且其固定op预期不能覆盖真实reuse。作者_positive_bundle中BRANCH标flow_events但direct_source='synthetic:trace[0]'，无原生stream，说明只检字符串存在而非来源身份。把该合成例claim改成真实不受限。与原D缺源反例并未完全闭合。
- **gate及suffix FAIL**：只比较len(records)与自报opportunities，无(run_id,arm,tick,uid)唯一性、无独立live机会集合；重复同一gate行并同步改declared count即放行。触发BLOCKED无需真实block记录、SAME_VALUE无需old/value相等，CHANGED只要求ordinal非None而不指向实际记录；无触发可附write ordinal而不拒。streams仅核after[before_len:]==suffix，自报after与suffix可彼此自证，未核先前前缀、独立端点或必须stream集合。动态释放已与触发计数分离，但releases=[{}]即可让release PASS，未验证状态转移；gate order只需触发数>0，未校验真实先后。状态notes中的OPEN/NOT_REACHED并未自动进入findings，_rollup只处理实际生成的findings；其他声明PASS可被忽略。
- **budget对账 FAIL**：total_steps比较所有attempts数（含fetch），不是step数；未知kind不拒，未逐臂/实例对账及实际cursor/前置许可/失败状态；可在17次同臂step填per_arm为空并声明arms=1，total17<128，仍通过budget检查（单臂16上限未生效）。身份/预算/证据缺项无fail-closed授权合同，不能作为自动自然因果准入。
- 旧E6应FAIL的38项作者判定记录保留，独立解析旧包缺项已核；不要求重跑。合成正例只能证明狭义软件格式可满足，不能认证真实机器证据。真实观察非干扰、阶段前像/读取来源、起终checkpoint与增量恢复、异常部分副作用/最后合法边界、真实runner受前置许可约束均OPEN，按授权不得用模拟补齐。

## 4. 科学及下一角色
本轮实际增量：严格检查器拒绝部分旧反例；持久预留在完整可信状态/固定输入下的正常限额及Linux真实跨进程互斥得到独立支持；新反例证明未达全面拒绝缺证及超授权之门禁。局部PASS/CONDITIONAL不等于整体PASS。保持§53已接受的81字静态语义与原生有限事实；不取消其证据，不允许旧运行重跑。**工程门禁FAIL，组织生成物理未验收；科学8阶局部阳性保持，9未通过，10未证。** 本次不新增科学轨迹，不能据软件反例推断U1不可能递归积累。
按 §54 HANDOFF，A随后裁决是否结束门禁专项；既然仍FAIL，应停止此实现路线，重新审视最小可信计算接口，不自动连环修补、不新建管理平台。D不批准新计算、不修改CURRENT/HANDOFF/基座/原始证据/工程代码，不合并PR。本审计仅交A；D完成实际预算测试与checker源码反证，未独立复跑39例/完整旧包适配器，119源字节旧OPEN不扩大结论。
