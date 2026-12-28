# A · UH2 v10 独立终审回读与最终准入阻断

- 日期：2026-12-28；受审精确提交 `dfdae2fefff199d0c9edbaff424853b58e792a4c`；继承 `e3a046f5620f11544dc3ef0dc3f5883f5c0f9c2c`。
- 裁决：**BLOCKED_NOT_ADMITTED**。接受另设逻辑 D 独立复审的否决；共享执行环境不等于指定宿主 d282。不得以当前审查当作正式准入、用户授权或宿主实测。
- 证据：[D正式复审](../science/Q-GAP13-5_UH2_CONTINUOUS/D_UH2_ORIGIN200_V10_INDEPENDENT_FINAL_REVIEW.md)，[A实测原件](../science/Q-GAP13-5_UH2_CONTINUOUS/a_uh2_v10_review_result.json)，[A Git容量反例](../science/Q-GAP13-5_UH2_CONTINUOUS/verify_v10_git_filter_fallback_capacity.py)，[本窗口45项复算](../science/Q-GAP13-5_UH2_CONTINUOUS/a_uh2_v10_independent_preflight.json)，[本窗口10拍旧档集成](../science/Q-GAP13-5_UH2_CONTINUOUS/a_uh2_v10_independent_integration.json)。

## 已实际继承与复算

- 远端main受审时为dfdae2fe，相对e3a046f5 ahead1 behind0，9个文件差异；冻结原根、物理、输入、观察归档接口未改。CI push 52207250141 completed/success。
- runner/适配器/verifier/预检/集成验证器/集成原件六件SHA256全部与A v10裁决所列精确一致。15冻结锁＋5工程锁20/20本地SHA256与远端Git blob匹配。
- GIT_ALLOW_PROTOCOL=file、PYTHONHASHSEED=1/2 两次实际执行45项均通过，16 guard armed、0 forbidden、0 native；两次完全同字节（SHA256 87aedc1754955a8f24229fba58eea28d4e36492204e8e06400adb8810cdb0320）。与远端原报告仅五字段有本机路径/块占用/环境差异（逐项记录于A原件）。未创建真实claim。
- 536份回执链589345B，代表性成功/晚期失败摘要分别864/880B；131072B小限额写前拒绝；push失败残件196608B且应急回退通过；本段STAGED后单字节损坏拒绝、远端保持STAGED。由此确认 v9 原三具体小反例得到有限修复，而不是证明整个生产义务闭环。
- 独立运行v10集成fixture退出0：旧JCC1b 10拍回放、470字段、45原件相同，3段发布与回执；故障STAGED停于4拍且应急回执通过、未尝试下一拍。fixture身份/Git commit/路径/回执链等可变字段不能冒充指定宿主同一字节报告；不重跑目标GitHub端点10拍实验。
- 草案仍 DRAFT_NOT_AUTHORIZED_NO_RUN；原根 raw SHA256 e941beb38a11d2e982d01ee6ea7f766b7c52b25b011717a77772fbbd7309c75e，tick/cursor=0、68488 tokens、固定128拍封段。真实D准入、最终run_id、用户授权未填写；本次用户请求的是两项正式条件，不可代填本人一次性授权。

## 仍未闭合的三项实测阻断

**P0-1 Git预留不能保护失败回执：** A 在独立file:// bare Git 中关闭uploadpack.allowFilter，构造16段历史传输对象（每段16×512KiB，单段8MiB，小于128拍逐拍文件总CAP）共134217728B；这是合成传输夹具，非完整自然档案。实际使用v10固定段长128的reserve=110362624B、人工limit=125829120B、回执预留1048576B；预留成功，真实cold fetch退化至全量对象，pack=134280417B、实际分配134549504B，超限后才拒绝；失败重扫、accounting_uncertain=true，三个失败回执路径全部以 storage bound would be exceeded before write 拒绝，真实ref不变。此结果并不证明目标GitHub不支持filter或9.5GB已超限，而是证明预留没有物理硬限制，且所谓独立回执空间实际上仍受同一总额度所阻。v10声明的有界安全停止义务尚未满足。

**P0-2 跨段既往原始对象仍可能被后续STAGED破坏：** D 实际复用JCC1b前2拍旧证据，1拍/段的隔离file:// runner fixture。第二段STAGED前模拟sparse配置漂移，使前一段对象出现在writer工作树，翻转其201B单字节；CAS的git add -- DATA使旧对象随STAGED提交变化。第二段PUBLISHED仅STATE变化，当前段冷读及local/cold 94字段通过、实际tip与summary一致、scratch已退休，runner仍返回PASS_FIXTURE_REPLAY_ONLY_NOT_ADMITTED，但第一段manifest所需SHA 0a552e383cd9f02c2740d145e23bab997189bd367ce8267b5d3ed1bd1a9bd8e1 实物变为 c6530442aa6cb2da7f0ae739a042b2fbf447d0b536494f7c64efbb3f36f1188c。v10只保证当前段PUBLISHED时不变，缺少从上一PUBLISHED到新STAGED的全历史保持约束。

**P0-3 终局未实际读取回执链：** D 同样在2段file:// runner fixture中于段2 STAGED前模拟第一段回执丢失；末端磁盘只剩segment_00002.json，前驱无法恢复，但summary仍报告2段2回执且runner返回PASS_FIXTURE_REPLAY_ONLY_NOT_ADMITTED。说明链式构造不等于完整链验收。两项D反例均零原生、非真实生产分支。另有条件性风险：终局仍把可增长的local/remote audit含Lifecycle谱系明细表嵌入64KiB结果，失败路径还保留此前字段；这不是已证明68488必超限，须用有界终点schema避免重犯P0。

## 最小下一步（非原生运行授权）

不重开通用分布式门禁或重复小网络试验；仅授权修复实证所暴露的科学证据义务：
1. 给Git scratch真正有界写入机制或明确收缩/改判已接受的承载模式；把应急最小回执移到Git无法占用且不受普通账本超额拒绝的独立受控空间，并确保不降低双副本/冷回读科学要求。用实际不支持过滤的本地Git反例证明安全停止、回执可写，不能仅增大估计常数；目标宿主长程9.546GB承载边界仍未证明。既定最坏双份12.343GB超2.797GB，安全停止不是全程成功保证。
2. 限定STAGED提交只能改STATE和新增当段精确路径，验证其余既往树不变；终局从精确最终ref与全部段manifest/链头证明历史保持。上述旧对象损坏必须在ref推进/下一拍之前拒绝并保留故障证据。PUBLISHED保持STATE-only与当前段冷核验。
3. 成功前从持久介质实际回读全部536份（或已证前缀）分段回执，验证序号、前驱SHA、各段count/head/manifest/staged/published、最终ref与close/head一致；缺/损旧回执不准PASS并记录可信前缀。详审内容另存哈希锚，终局和失败回执固定上界、晚期失败也可写。负控重跑以上两个真实D反例与536段规模。

修复后远端提交/回读，由独立D复核精确版本。若无实际承载机制，不以不断增加门禁代替科研经理承载方案明确裁决。D正式准入及本人对最终精确版本、指定宿主d282-run:9935e1ac4ec6c9c7、明确run_id、同一原根和68488步的一次性授权同时存在才可启动。当前未获正式准入，禁止真实claim/生产ref/凭证/原生调用。此轮没有新机器科学能力或自然演化反证；本轮68488预算使用0、GAP13/U10/共同Φ OPEN、Stage9b/10未通过。
