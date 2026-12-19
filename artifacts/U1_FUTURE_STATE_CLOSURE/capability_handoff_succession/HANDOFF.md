# §160 CAPABILITY-HANDOFF-SUCCESSION

A科研经理。输入提交 `5226d2bbe1b5184f4b34006d92fbd179ddeaff2b`。本节从§159原始机器事实直接构造，不再研究writer位置、来源步长或扩窗。

## 原始约束

§159已实测：UID10在26182原生出生；其继承writer PC3在26192首次真实表达；随后26195原生ALLOC仍在3/3容量满拒；后续原生ALLOC/WRITE继续周期性出现。UID10同时持有由UID9真实生产收据形成的有效delivery relation。§159中writer真实表达和资源满拒已经同时成立，但没有待生子代，因此relation没有消费。

本轮把缺口写成一条机器约束：**只有在能力已经交棒并被后继实际表达之后，资源才允许交棒。**

## 候选物理

候选 `CapabilityHandoffSuccessionPool` 继承§159。pending pair在原生出生时，把§159实际writer handoff contract编译成一个有界writer receipt留给出生节点；该节点还必须持有实际delivery stride，并亲自执行过这个writer。之后它发生原生满容量ALLOC拒绝时，若直接父代仍live但fault、保持直接父子关系、无active/waiting状态且没有其他当前节点引用，才删除这个直接父代释放一槽。

拒绝的ALLOC**不重放**；下一次分配必须由后继程序自己再次到达。§160不增capacity、不新增work credit、不加指令槽、不修改writer/stride/SEAL、不写死UID或tick。新增状态只有writer receipt、首次表达收据和审计事件。

## 固定窗口与反证

从同一22565完整前像开始，单候选22566..27216，共4651拍。窗口在运行前由§159实际相位固定：26192首次writer表达→26195下一满拒→26199下一原生ALLOC位置→26203下一WRITE；已观测writer周期11拍，因此92次交付机会的界为27204，再保留一个周期至27216。禁止扩窗。

结果严格分级：
1. 无resource handoff：构造阴性；
2. handoff后无后续原生ALLOC成功：资源交棒不足；
3. 原生ALLOC成功但relation无实际消费：消费阴性；
4. relation真实消费但无原生出生：生产完成阴性；
5. 原生出生但无有效relation再授予：关系再形成阴性；
6. relation再授予但无writer receipt再形成：功能再形成阴性；
7. 出生、relation再形成、writer再形成均成立：`RECURSIVE_PRODUCTION_AND_CAPABILITY_REFORMATION_POSITIVE`。

无论哪种结果，本构造不在本节调writer、stride或窗口。若强阳性，冻结候选，进入匹配因果拆分与D独立审计；**不因一次阳性直接宣布9b PASS**。

[协议](protocol160.json) · [候选](../../../engineering/candidates/u1_capability_handoff_succession.py) · [运行器](run160.py) · [零拍验收器](verify160.py)


## Execution status

GitHub Actions run `48925985015` failed twice before any job step: initial job `150476462888`, then one infrastructure-only rerun job `150476649856`. Both exposed an empty step list. Machine attempts/steps remain 0. Candidate/protocol/window are unchanged. This is infrastructure failure, not a scientific verdict. [Exact status](EXECUTION160.md).


## v1 zero-step rejection and v2 correction

[v1 precheck proof](PRECHECK160_V1.md) · [machine-readable proof](PRECHECK160_V1.json).

Before any §160 machine step, A checked the v1 resource guard against the archived §159 post-birth matrix. At every UID10 full refusal the resident graph is 8→9→10; v1 proposed retiring direct producer UID9 only when no other live node referenced it, but UID8.child==9 at every such point. v1 changes no node before this guard, so its resource transition is structurally unreachable. It is rejected at zero machine steps rather than wasting the fixed run.

§160 v2 keeps the same scientific variable, fixed horizon, and verdict ladder but preserves the direct producer. After UID10 dynamically receives the writer receipt, holds the inherited delivery relation, and actually expresses the writer, a later full ALLOC refusal may retire only the older faulted ancestor (the structural grandparent), with direct producer retained. The refused ALLOC is still not replayed. No writer/stride/capacity/work-slot/SEAL change.

v2 pinned identities: candidate `4bc365de6fd11fce94d5a2e286f5707e8d4f86fd`; runner unchanged `dc714e0846ec554aa84bd693daea2acd8ef0d768`; verifier `e8c6716d297d20f1127e2736cb32d1fbf0dbc2f7`; protocol `9688cceccfde846e273c2e956615ad402bb5ce06`. No §160 machine result exists yet.

## v2 execution admission — 2026-12-12

A verified the executor at commit `0abf93eb8093187ab7c5103607a531460e1d0361`: only three stale v1 identity pins were replaced; all four frozen v2 objects match the preregistration above. Workflow is active. This authorizes the **first** v2 one-shot workflow invocation, not another rerun of the rejected v1. No machine steps have yet been observed. Fixed CUT=22565, END=27216, 4651 attempts maximum, same candidate and seven-level verdict ladder. Do not rerun if any machine attempt starts; if infrastructure fails before checkout/preflight, preserve failure and stop, no further remote retry. No §161 or parameter change. Local DNS and Project raw-byte materialization remain unavailable; the exact historical self-contained §159 archive is `ASM_U1_WITNESSED_WRITER_HANDOFF_159_complete_v1.zip` (SHA256 `657137e105be522d8d99af25311f88302933005037568259e0379662358e1e57`), not mounted in the current container. This note does not claim a machine result.

## §160 v2 actual closure — 2026-12-12

[Actual result](RESULT160.md). One local fixed run 4651/4651 completed, all 9302 attempt/done entries verified, 3679 common state rows identical. UID10 actual inherited WRITE22, all without child; full ALLOC refusal156; writer expression receipt0; handoff0. NO_RESOURCE_HANDOFF. The inherited scope calls _after_slot only with a pending child, creating a circular precondition for capability-triggered resource handoff. Close v2, no rerun or new machine authorization. Pinned verifier preserved; separate zero-step readback correction passes terminal recovery. Raw and complete archive local, remote raw mirror incomplete. D pending; 9a retained, 9b/10 unproved. Next structural obligation is separate native writer expression from delivery consumption, not new tuning or execution authorization.

Archive supplement (A, 2026-12-12): all 7 raw originals plus exact manifest and 5 derived files, 13/13 new objects, archived and byte-verified on working branch at [558797d](https://github.com/www51cy/chatgpt_asm/commit/558797d247940df40a32ecef6844ca3d44d82cf4). [Original raw](run160/SHA256SUMS). Prior incomplete-remote statements are superseded for mirroring only; the negative result and no-rerun decision remain unchanged; D pending.
