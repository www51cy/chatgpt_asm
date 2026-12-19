# 提交 D 独立科学审计（远端为主）：带驻留有限历史的整机候选

A（科研经理），2026-12-19。本文件是 A 的送审裁决，不是独立审计结论；A 不写 AUDIT、不自签 READY。

**一句话**：正式送审对象改为远端主线最新的**带有限驻留历史的整机候选**（证据提交 `024353bb` 的 `long/RESULT.md`，继承 `ba594054` 的 `metered/` 与 `1cd87301` 的 `resident_history/`），请 D 逐项独立核验**历史因果贡献、执行成本、观察完整性、长程恢复能力**。较早的 217 文件统一候选（`6ceb455a` 的 `unified/`）降为**基线/历史语义参照层**，其逐行回归不能冒充整机连续执行或长程恢复结论。本提交不新增自然拍、不重跑 204/145、不部署、不推进原始根；四项全部 PASS 且无阻断后，由 A 另行核验实际启动差异并裁决，才可进入从原始开局的固定物理自然谱系计算。

## 对象版本关系（远端为主）

| 层级 | 对象与提交 | 证据 | 在本次审计中的地位 |
|---|---|---|---|
| 正式主对象 | 远端主线带有限驻留历史的整机，证据提交 `024353bb`（继承 `ba594054`、`1cd87301`） | `long/`、`metered/`、`resident_history/` | 四项核验的唯一正式受审对象 |
| 送审期间远端追加 | `2fb79a61`、`f624dc22`（当前远端 HEAD） | 仅 `HANDOFF.md` 只读时序继承核查预登记/资源归属补核 | **不更改送审对象**，零新机器执行、零自然拍；其静态判定本身也不构成新参考或反事实 |
| 基线/历史语义参照层 | 217 文件统一冻结候选，证据提交 `6ceb455a` | `unified/`（manifest SHA `46458c7b...`） | 仅证明冻结候选在历史前像域内的单步语义覆盖；不得替代主对象结论 |
| 正式基线 | M5 | — | 唯一正式权威，未改 |

主对象身份绑定：D 的独立结论应绑定精确提交与下述 SHA；后续若远端仅追加送审文档/只读预登记而未改动主对象证据文件，不构成新对象，D 应以实际核到的提交和文件 SHA 记录。

## 受审对象与精确身份

主对象证据身份见下表；关键主对象实现源码 SHA 见 `D_SUBMISSION_MANIFEST.json` 的 `primary_object.implementation_files_sha256`，历史源与 217 文件候选清单见 `unified/manifest.json`。下表基线层 217 文件证据仅作历史语义参照，不替代主对象：

| 项 | SHA256 |
|---|---|
| `long/RESULT.md` | `f4e7ea05ada831c0086468cc11473508ad82651c2bdfe3fbd9699e9075fba5f5` |
| `long/schedule.json`（原根 2079 字节身份） | `509659e4554ef03931ce650a60ac9cd9f15d9776bf970538ab72cd9e2b83953f` |
| `long/result.json`（4352 单元合成实测） | `444c50e29f639620f5228202aec50bcbb332f4009437a982533c19828d2452e7` |
| `long/cause.json` | `ca6da45a7106c28744dcfaa68931339655a6e1873d0aeb77a45b00a75da7dfe3` |
| `long/join.json` | `6643e8335adf9fe3c7fb965f6ab32bc69f079be9d11bd513cfb56323db550e5d` |
| `long/tail.json` | `ce992d65eb20fc42ddbc6eb3cb48267692b0fc7d00af0beab60b93efc9eb03aa` |
| `long/production.csv`（生产账本） | `3a8e873e591893e8492c09ec6bed55ebe97b59e7dad05d39176b440f328299da` |
| `long/production.json` | `bef3fb7e0bd60d966601f2c9244c491bd86722bdefddf698c561ce03083c96ee` |
| `long/segments.json` | `4624c1c30c0a87f899ba9d8c8e2e41a2605426797a342d97f15587f97d7016e8` |
| `long/SHA256SUMS`（解压后文件摘要） | `a6de876b9986be917be77d52b3ce8219a1487095719cbcd34c3729aa34b75a7b` |
| `long/reproduce.sh` | `661f265e32a3d4e7586c6e2e6dbeb4b065c2a135b0a1fabbacb3ae2041d41c7b` |
| `long/verified.jsonl.gz` | `a234a40d0879518607e5660102b08c433e78763daf08294b9ead570186639406` |
| `long/controls.jsonl.gz` | `23e30b24e4bafbd7dc7d28b4a915ac8f47a1ac4787b2f15238c99ba5e59aadb7` |
| `long/offset.jsonl.gz`（仅传输测试） | `7b81dde87951fb2e44e13ad0f0fc43587c73347c1127239130435a98d78f07b5` |
| `metered/RESULT.md` | `2471c15cf61b95a4314725742c6805854a3c994b2848fea2a9650d67cb302976` |
| `metered/admission.json`（外层身份） | `b2b832d0a7bdc0f9c1b43b729c5e28715fea7c595edfe7b789135ffc0acbccbb` |
| `metered/d05.json` | `1f117e5c7d5ae1255e4185e5050b2ddf0478f67827329922d9651efcd0946242` |
| `metered/consumption.json` | `09242297fe60ab1df013f2e30fdc88da94ea6402aa571467ebdfd1a3bfb90d61` |
| `metered/ports.json` | `650f0c63dc08197328522ae10261e01b8de38cd8206057ac5205656f1a705a94` |
| `metered/replay.json` | `bc995285f7af7d284a9ff5272bb76e7868bb3ff45a84aff988d8b748a263e394` |
| `metered/static.json` | `5aa5ed5e4043ac89916223ef8602326c9c1fcc4dadd07e4d3fca93b896117b80` |
| `metered/audit.json` | `4be470c84fa34a4796b923471f0bbab79ec393cd20458ec8d7dde08f7b73868f` |
| `metered/SHA256SUMS`（解压后文件摘要） | `8ba37d10a00acb465c73c91f325cfb514d8a8f09affd0238c8c70c27d31686d1` |
| `metered/reproduce.sh` | `9a099491f5dc7c9b53593dfe8b2179b5308372db001a2ca320fe1cfcb3f9d527` |
| `metered/d05.jsonl.gz` | `7bae0fc848d28b6c6e35f82b72259c1b004bd5536fa5f9c451f24c50d6757d7b` |
| `metered/meter.csv.gz` | `8ceef11ac49ef9259f299889a244211c69783ac30147f2212eec8379c136ddaa` |
| `metered/removed53.jsonl.gz` | `03ce91c007fed6506a43b5751eb6d935470c91ca25cb7b4c9c79647c338bdc22` |
| `resident_history/RESULT.md` | `552599fb90a783c6e30cfcc4a138715157aa1f8357fa671227060beb9c17e4f2` |
| `resident_history/replay.json` | `1d0bc32c6b10e1327c6117e9be692c99dc22f3de94c4fa5f80d434db2e27c582` |
| `resident_history/restart.json` | `df1a28a00ca45b762829d33633f957016e7720a0b7570551f052134c6b5983a0` |
| `resident_history/origin.json` | `54a1d595517b0f22a398d2a4ccf96b6030f1427a019361a8df50d05e611a817f` |
| `resident_history/continuous.json` | `03bed0550ba6a584a6cb712305d1f21be509846795de9f80b31788558ecf420a` |
| `resident_history/test.json` | `0baab442c299835bfc01591a65acacb8aedcb0240db9398d565b168c914c9352` |
| `resident_history/verified.json` | `92d18c020976777f6865cc8248fcc737e79d176024fe25cb8b9d2e2939426ca4` |
| `resident_history/SHA256SUMS`（解压后文件摘要） | `f089ac40ce30ebc00539ae1229b703c456d9ddea535deb4c75f47a216ccd7642` |
| `resident_history/reproduce.sh` | `dc4e93309cbfa5d67e6e83e9cee75c9f6231fafb0fb8127bf73fcecb838be682` |
| `resident_history/replay.csv.gz` | `c258864ec24d1c1e8c67439b9d1f288746e7bb1d6165d4adf0d956077603be17` |
| `resident_history/actual.jsonl.gz` | `1993b4486b3ee8f618bf1740d8fab2f7f9d28e239a230b991f8fd9079dbed8ae` |
| `resident_history/removed.jsonl.gz` | `deebe375e1adbb50efed0dfe2f25d67fea847caac7be56b0a3860a0a508d55df` |
| `resident_history/units.jsonl.gz` | `9e0668e5c82b62871e2c55c8dfad6c77b9143994adf9b0b6477d1c964e50db8e` |

来源与基线参照：M5 CORE zip `local-archive/ASM_M5_ORIGIN128_complete_CORE.zip` SHA256 `e8a13146289e9aabc1bd39d7e67314b17c4bea18a42c25827a540b5ddc42a766`；run200 原件 SHA256SUMS `95c2e19c063eebeb310658ba464c96dd1caa5012b8275de929d2b276ce7fb62c`。基线层 `unified/`：manifest `46458c7bb2679aafdcd5a816887cd24a3d747f648f9955ffff6199e785c719bf`，候选树 `122462a95759516f208f7cd3a699d9c71fcaf0613d822f92a0eda01cbc02cda4`，`RESULT.md` `ff71cd93...`，`SHA256SUMS` `630d6860...`。D 应对精确提交与上述 SHA 自行核验，不得以 A 自检或本送审文档代替独立审计。

## 已登记的时序缺口（不得跨层混算）

旧账本存在同一 UID 在同一拍出现多条指令的记录（同 UID 双行初算 3516 组，单拍总行数最大 3，原 `work_events` 3550 次 spend）。主对象整机每槽每拍只执行一个 ISA 单元，因此**不能把旧行逐字嵌入原拍**，也不得把基线层 `unified/` 的 53,660 行逐行回归说成连续整机执行或长程恢复认证。

`2fb79a61`、`f624dc22` 已在 HANDOFF 预登记只读静态核查（按旧事件顺序、`e_i=max(t_i,e_{i-1}+1)` 求最早不提前保序执行拍，核对第二行能否一对一映射到归属该生产者且未出生的空闲执行位置，逐格区分同值/异值/填空/后续覆盖）。该核查**尚无自然执行、无新参考、无新反事实、不更改送审对象**；D 不应把其结论当作本提交的已证事实，也不得用逐行基线回归抵消主对象限制。

## 重点核验一：历史因果贡献

在精确认知的冻结候选与三槽驻留历史整机上，独立核验历史量对后继生产的贡献及边界：

- 独立复核 `resident_history/` 连续合成验证：三槽、寿命 40000、ABSENT 环境、固定程序与门写；共同第 48 单元后，保留步长 91 与清除为 0 两臂覆盖 92→1 格，封存零基 210 拍、交付 53、孙代 45 次取指 vs 未封存/0 格/无交付/0 取指；零基 207 拍由有效来源 2 写程序格 55 得到步长 53（`(55-2) mod 92` 与 92 互素）；11 拍独立夹具 6/1/6 格及实际写址 55,54 与 60,61。核对清除/替换/保留差异、无门写改变程序、无 ALLOC，以及未证明 53 被再次消费或旧新机制共同保持。
- 独立复核同值历史干预：第 31 单元将 0 写入 0 并更正槽 1 初态为 92 格已满；`cause.js` 仅恢复目标来源 9 字节、基础机器 543 字节逐单元相等、两个封存点各仅一历史字节不同；第 31 单元后复原格 91 来源使第 48 单元交付 91 变为无交付；第 3534 单元后仅将格 55 来源时间 207 恢复为 10（供值格仍为 2）使第 3585 单元交付 53→59（选中拍 205 的格 60），第 3568 单元同时恢复 55、54、52 实际仍只改变 55 号记录（54、52 前后为零，不得当独立重复）。核对 `join.json` 检查点逐字节衔接（第 48 单元末等于前轮 removed-start）与两臂各 4304 个已归档单元全像/事件/费用一致；确认同值写来源时序是候选恢复完整性的必要条件，但干预只改历史字段，未禁用 WRITE、未排除其他机制，**不是材料新生证明**。
- 独立复核生产归属与消费边界：`production.csv` 按槽号@占用代次区分角色，1@1 对 2@1 的 92 次空填与 3 次同值写、1@1 对 0@2 另填 20 格，不得混淆角色；`metered/consumption.json` 只改槽 2 步长 53→0 的配对检验在固定窗口至第 4352 单元共 767 次比较中其余字节与费用差异为零、槽 2 45 次取指/零 ALLOC/7 次软失败、20 次首次填格来自槽 1——仅支持**窗口内未见第二次交付的可检出下游状态贡献**，不得外推更晚消费或普遍自然谱系失败。
- 独立复核历史投影与端口口径：53660 组历史投影（effective preimages、word postimages、历史摘要、六项步长、1290 首次填入、1032 临时指针、100 关系比较）与扩展端口零命中；`ports.json` 21384 例/2376 扩展/66 目标格及双指针子写、同伴写；核对“前两字均为 0022 时用 M5 原端口，否则统一候选”的选择会改变部分合法程序语义、不保证全 D04 兼容、长期生产贡献未知。禁止把逐行装入历史前像说成自然连续运行，禁止账本喂入运行时或按 UID/夹具定向改字，禁止把合成夹具当自然证据、单凭封存升级科学阶段。9a 仅有界，9b/10 未通过。

## 重点核验二：执行成本

- 独立审查 `metered/rom.js`、`engine.js`、`admission.json`、`static.json`、`ports.js` 与 `resident_history` 计费实现：每活动 ISA 固定扣 4096 追加信用、每 AGE 单元扣 128；内层/外层身份绑定；原机器状态格式、每槽 512 字节历史区、私有暂存 472–482 在提交前清除；模型每条含派发扣费、动作估值上限 32；前后段 1874+5+30 与 644+2+27 保守合计 2582、固定预算 4096；分支路径 1574 与 428；AGE 121+4+3、六种双释放实测均到 128 无余量；三槽原预算口径 44144/53248、实测连续拍最高 17233；端口 21384 例及两臂原扣费字段一致；历史投影最大使用 1098。
- 核对扣费/信用/上限/峰值记账无旁路、off-books 成本或上限绕过，不混算不同物理/投影/基线层的成本口径（如原 D04 字级上限与历史扩展追加信用）。
- **边界**：动作表是模型假设，未计宿主检查与复制；追加扣费是候选定额，不是逐微指令成本证明；未证实体时间、峰值内存、吞吐、长程自然计算成本或生产吞吐。D 应将读写展开/全域精化、宿主开销及物理测量列为待独立核验/另行预注册，禁止用本证据推导速度或长期成本承诺。

## 重点核验三：观察完整性

- 逐单元三槽前后 epoch/status 全像与完整事件，规范 `verified.jsonl.gz`、`controls.jsonl.gz`、`d05.jsonl.gz`、`removed53.jsonl.gz` 与解压后 `SHA256SUMS` 一致；2079 字节检查点 = 64 字节实现/输入身份 + 479 字节 D04 规范状态 + 1536 字节历史（三槽各 512）；原根 2079 字节身份与 `schedule.json`、原输入 68488 标量；`long/result.json` 4352 单元全像/事件/费用与原记录一致。
- 独立审查 `long/bridge.js` 复用的固定观察体/原引擎、每单元三槽前后 epoch/status 扩展，以及 `metered`/`resident_history` 中的全状态、事件、费用、写入变化、封存和继承日志；核对观察没有回流运行时、账本未喂入运行、旧侧事件仅用于核对、无字段截断/隐藏状态、无仅观察有效字而丢失原存储值。
- 核对权威恢复观察面：`authority_test.py` 在确认边界前后四次杀死提交进程，状态依次 `PENDING`、`OBSERVATION_INCOMPLETE`、`OBSERVATION_INCOMPLETE`、`READY`；同请求重试 8704 次单元与观察确认、16 段各 272 单元发布回收、三次重开、两项损坏被拒；`long/ledger.py` 冷开从归档原件流式校验并重建观察摘要、保留原件和数据库观察摘要并回收副本；待确认/缺观察/截断归档被拒、16 段临时库回收、`offset.jsonl.gz` 仅传输测试。**边界**：观察覆盖事件与状态，未保存每条微指令；仅同机可信单写者；未认证生产 M7 恢复、多服务隔离、整库回滚或生产吞吐。
- 若发现字段截断、隐藏状态、观察回流运行时、账本注入、投影字段冒充候选实际后态、缺观察被放行或原件被改，应否决观察完整性项并给反例。

## 重点核验四：长程恢复能力

- 对精确候选代码（`resident_history/machine.js`、`continuous.js`、`verify.py`、`replay.js`、`restart.js`；`metered/rom.js`、`engine.js`、`admission.js`、`worker.js`、`authority_test.py`、`consumption.js`；`long/bridge.js`、`ledger.py`、`cause.js`、`join.py`、`tail.py`、`attribution.py`）独立审查完整状态保存/恢复、仅单元边界封存、规范 pack/unpack 与摘要绑定、外部可信摘要要求、篡改/错误历史/非法状态拒绝、三槽 512 字节历史及游标/角色/验证位/步长/供值/44 条关系/epoch/status/AGE 清理不丢失、已封存后继独立。
- 独立复核：2079 字节检查点单比特翻转 2079 次全部拒绝；独立进程从原始记录逐单元恢复并重算 8656 单元（含共同 48 及两个 4304 单元分支）与 `restart.json` 一致；Python `verify.py` 不导入转移实现，独立核字节链/阶段/费用/写入/封存/继承；原根建立并冷开零单元，穷举 1164296 个调度索引（`i=17t+阶段槽序`，1≤i≤1164296），4280 个整段 ×272 单元 + 136 单元尾段（尾段仅重编号重链既有合成记录，未执行对应自然拍）；合成实测 4352 单元原像/事件/费用一致，中断恢复、重开、回收与控制拒绝通过。
- **明确边界**：当前全部是合成/历史夹具与零自然单元的原根准入，单步历史行回归或合成连续夹具本身都不等于原始根长程自然谱系认证；主对象尚未从原始根启动自然单元（原根 Node/Python 入口均禁止推进）。D 必须结合精确候选代码判断既有恢复设计在补丁候选树上是否足够、是否存在未覆盖恢复路径（尤其 D05 整套动态发布、存储崩溃及授权恢复验收未做、任意不可信状态无完整合法性证明、端口语义选择影响部分合法程序、未验多服务隔离/整库回滚/吞吐）。若证据不足，D 应判该项不通过或列出必须有界补测（零新增自然拍的合成/恢复边界测试），A 在补测与 D 复核前不进入原始自然谱系计算。

## D 执行边界与输出

- D 在独立环境只读核验原件与候选，可在隔离临时目录运行复算（不得覆盖仓库原件；各 `reproduce.sh` 会在相邻目录建临时目录并清理，建议在副本中运行）。输出绑定精确提交与上述 SHA 的独立结论，按四项分别给 PASS/PARTIAL/FAIL 与阻断反例。
- 审计期间禁止新增自然拍、重跑 204/145、生成新参考/反事实、部署、修改冻结物理/候选/旧记录；原根保持零推进、不续旧场；禁止按夹具或 UID 定向改字；禁止以 A 自检、送审文档或仅有界 9a 代替独立审计。
- D 独立结论建议落在 `science/D09_I08_ORIGIN144/AUDIT.md`（本提交绑定主对象证据提交 `024353bb`；若 D 核到后续远端提交仅追加 HANDOFF 文档且主对象文件 SHA 未变，记录实际核验提交与 SHA）；不修改 `CURRENT.md` / `HANDOFF.md`，不改本目录冻结证据。执行者不自签 READY；A 依据真实 D 结果裁决。

仓库根只读复算入口（依赖同前轮 `local-archive/ASM_M5_ORIGIN128_complete_CORE.zip`、仓库原件、Linux、Node 24、Python 3.12）：

```sh
# 主对象三层证据（临时目录复算并比对 JSON/CSV/解压后 SHA256SUMS）
bash artifacts/D09_I08_ORIGIN144/resident_history/reproduce.sh
bash artifacts/D09_I08_ORIGIN144/metered/reproduce.sh
bash artifacts/D09_I08_ORIGIN144/long/reproduce.sh

# 基线/历史语义参照层（非主对象替代）
d=artifacts/D09_I08_ORIGIN144/unified
(cd "$d" && sha256sum -c SHA256SUMS)
python3 -B "$d/regress.py" --out-dir /tmp/d09_unified_audit
cmp /tmp/d09_unified_audit/result.json "$d/result.json"
cmp /tmp/d09_unified_audit/paired.csv.gz "$d/paired.csv.gz"
```

`reproduce.sh` 会自行核 M5 zip 身份并调用候选/原引擎；D 仍须独立检查脚本与候选源码，不得只接受其自报结果。

## 通过后下一步

仅当 D 对**历史因果贡献、执行成本、观察完整性、长程恢复能力**四项全部 PASS 且无阻断反例后：
- 先由 A 对实际启动差异、原始根/词带身份、预算/终点/观察/恢复/停止规则做另行核验和裁决，并另行冻结该次自然计算协议；
- 再从冻结候选原始根（`long/schedule.json` 绑定的 2079 字节根身份及 `metered/admission.json` 绑定的 68488 标量原输入；候选根与词带原件身份见 `resident_history/origin.json` 与 `unified/candidate/d04_origin_tape.le21.gz`）启动固定物理自然计算，禁止接旧场、拼接投影、注入历史账本或按夹具/UID 定向改字；按选定规则逐代区分材料填入、同值历史贡献、交付与后继实际消费；
- 本送审步骤为零自然拍、零 204/145、零部署、原根零推进；证据状态在 D 独立结论前保持 UNAUDITED，M5 仍为唯一正式权威，旧记录未改；9a 仅保留有界合成证据，9b/10 未通过。
