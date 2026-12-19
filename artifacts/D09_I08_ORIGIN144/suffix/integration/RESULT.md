# A I-08 整机协调器分层成本与分离增量接续候选（零推进交付）

2026-12-17，输入 `00ecb63dda6d9245c18331ed745e301ebe9db837`，Draft PR #1，分支 `engineering/e1-e2-u1-matrix-contract`。按 `EXTERNAL_AUTHORIZATION.md` 执行零推进部分；继承并先复核已归档后缀验证器、`result.json.gz`/逻辑结果 SHA、真实2244/2448原件及固定依赖。原件只读，所有测试在独立分离副本中派生验证，不运行原生引擎、不新增unit/权威事务/参考、不修改物理/journal/观察器/历史。

**裁决/状态：零推进成本测量与增量接续候选完成，全部要求负例/边界证据通过，状态 `DETACHED_MINIMAL_INCREMENTAL_COORDINATOR_CANDIDATE_WAIT_D`；有条件的204单元整机工程对照复算未启动，返回 `PARTIAL/BLOCKED_NO_D_READY`。** `science/D09_M7TG/AUDIT.md`（SHA `37d3dd6b...`）仍将2448终点及第九组后审记为另行进行；本目录未见D对原2448终点的独立后审，也未见D对新候选冻结提交及零推进验证的明确READY，执行者不得代签READY或启动整机对照。M5仍为唯一正式权威。

## 固定输入与交付
- 继承后缀：`artifacts/D09_I08_ORIGIN144/suffix/result.json.gz` SHA `381591aa418687d52e8ae91f86ecffc0c1bf6d288e69938b6fe9ece3f16fc01a`，逻辑JSON SHA `0bc7842a49706807120ea81f55a86d8d6e07a540ae7a87b3c64e1092a919e9f9`，12拍证书链终证书 `d93c397ce814465c44a0604c3edd988d6a5434dfa7fedfe24c956473e49c50be`；验证器 `verify_suffix.py` SHA `299440c696ff635aff707ec2b3a13743c216d8826d0dcba986200554769ce99a`。
- 真实2244源场：`work132`（2360文件/11目录，DB `81aa9e4ecf69121fc76828f884d5ee9b41fbc0ab5f8d9ec504526c75c70356e0`）；真实2448终点：`work2448`（2515文件/11目录，DB `b0570b4d68f911ec46cf58b32500d915a753278cf1cef3576a76dd7a17be5b69`）；g8包 `6499246edbf92071fc93aa65c6b5a11544efbb12f47080e4cb87766afb813771`（28678472B，索引SHA `52089e9797cac706a42ebdd55c9964fe25fd959150bfec2bae3e81bd3649d8b3`，publish记录 `6d474ed24b26bab8d9508ed2d236d09b0aa8bfa8f2939d8457b4afab28cbe4fa`）。
- 固定依赖树 `d09_m7te_audit` 内 authority.py/store.py/m3.py/integrate.py/recover.py/tail.py/closure.py/continue2244.py 8项SHA在 `coordinator_result.json` 的 `fixed_dependencies` 中逐一验证并记录。
- 交付文件：`cost_measure.py` SHA `599908c69b42dc652b5cf0d6a0a4a7016b876ef928a0bdfb4362d34f9eea7d03`；`result.json` SHA `bf609a736b2fac368f7c88a384027601ae11a3fb26caff3f2107d07d6583c9e9`；`timing.json` SHA `b57655e1a3dc7faff02f44017308944dac3d08f48a963d301172dd4f1dbd5868`；`coordinator.py` SHA `b8b50de15c8e1e9d138e50bc790ab4870e9a5c2932645c8bb9400590c917296b`；`coordinator_result.json` SHA `7a7a0761af7b3261e633084393442814f56785308763e99b5e1a25a9c43c3855`；`coordinator_timing.json` SHA `eb5f6963150b21b6e8f4c0049cd5a59be91a1f035e5f2afb402ce4f20c73b955`。

## 一、整机协调分层成本（零推进实际测量）
`cost_measure.py` 按实际MRO（`Tail/Recovering/Integrated/Extended/OriginResident/StreamingResident/System`）给真实已配置类与`Ledger/Sealed/Packed/HashingReader`绑定分层计时/计数，在2244与2448的独立副本上只调用原已批准的只读`recover`/`state`/`receipt`（含旧行1）/`finish`/`reopen`及7类明确拒绝的变更探针。两次实际运行：源码/源场前后清单不变、副本前后不变；表行数精确保持（2244：runs1/units2245/obs2244/issued2244/archives133/requests4620/publication1；2448：runs1/units2449/obs2448/issued2448/archives145/requests5040/publication2），`conflicts=0`，新advance/权威事务/参考均0；`recover`返回READY/BUDGET_END且token/head与固定边界精确一致，拒绝探针报`NO_ADVANCE_AUTHORIZATION`/`NO_PUBLICATION_AUTHORIZATION`，2244的`finish`报`incomplete`，2448的`finish`返回BUDGET_END。
- 实际一次运行墙钟（嵌套计时不可相加，原样存在 `timing.json`，total_wall 45.087s）：2244 `recover` 7.0847s、重开 `reopen_recover` 6.9456s、`recover_warm` 5.03ms、`finish` 4.65ms、`receipt_head` 11.6ms、`receipt_old_1` 14.6ms；2448 `recover` 8.3209s、重开 8.3772s、`recover_warm` 4.59ms、`finish` 4.64ms、`receipt_head` 11.5ms、`receipt_old_1` 12.3ms。2244 recover内已观测`sealed.valid` 4996次共0.519s、`sealed.seal_bytes` 80次共1.067s、`ledger.one` 9213次共0.401s（SQL 0.276s）、`io.pread` 2448次0.055s；2448相应`sealed.valid` 8213次0.524s、`sealed.seal_bytes` 9次1.119s、`ledger.one` 10128次0.440s（SQL 0.304s）、`io.pread` 2754次0.064s。
- 实际结构计数：2244冷认证全prefix一次校验2244单元、132归档、2244观察（136次确认观察读取/哈希、264归档体读、264 manifest读与264 seal、4488历史行）、84个sealed对象（236582154B），峰值worker RSS 110288KiB；2448对应2448单元/144归档/2448观察（144确认观察、288归档体、288 manifest读与seal、4896历史行）、9个sealed对象（258102530B），峰值worker RSS 117596KiB。原M7-T-G 650操作（按类型advance204/confirmUnit204/observe204/packSegment12/confirmArchive12/reclaim12/finish1/publish1）与12个原tick记录实际解析：内部墙钟3376.161s、原advance worker墙钟6.0423s、全部worker调用墙钟25.9567s（可能嵌套）、full_auth记录93.9687s（13次）。
- 边界：写路径（真实advance/confirm/observe/archive/publish/reclaim）和为计时生成新事务被授权禁止，标`NOT_MEASURED_PENDING_D_AND_LIVE_AUTHORIZATION`，不猜成本；以上是原只读入口+原运行记录的测量，不是实时O(1)证明、不是整机提速结论，也不能代替D的2448终点后审或M3 guard。

## 二、最小增量接续协调器候选（分离副本零推进验证）
`coordinator.py` 构造独立最小协调器：使用固定M3 `store.py` 的真实 `Sealed`（只读lease与内容身份）、固定`root`/`catalog`/包身份、完整前缀链认证、逐确认守卫的真实token链与双确认（D=U且O(U)）、每拍19对象整组前后guard、归档前禁止回收、失败即转冷必需。冷认证从ROOT逐条核验实际132拍/2244单元/4620请求/收据与全部7张业务表，84个sealed文件；打开终场时先比对旧前缀逐表字节指纹（防旧行变更）再核终库身份，并 seal 第85个g8包并核对publish记录；g8包实际覆盖tick129–144共304成员（272观察+32段文件），重放仅消费tick133–144的19×12对象与35×12=420确认。核心不变量：`before`必须等于当前真实anchor，重放中每次确认均调用 `_guard` 检查seals/root/catalog/两DB stat与`pragma data_version`；任一项不一致停止热复用并要求冷认证；无新native unit、无DB写入、无回收、无新参考。
- 12拍逐拍重放实际通过：终token `u=2448,a=2448,v=5040,unit=9af729c8...,archive=395b8d6c...,locked=false`，终head `{index:2448,digest:9af729c8...,state:758521de...}`，12个动态承诺逐拍与继承`result.json.gz`完全相等，终证书`d93c397ce814465c44a0604c3edd988d6a5434dfa7fedfe24c956473e49c50be`相等；计数confirmed/observed 2448、archived 144、receipts/submits 5040、sealed 85文件265260626B保持有效；D=U、O(U)、归档边界、双确认、每确认guard、归档前禁回收均为真。本机分离重放耗时：冷认证8.64s、suffix打开0.23s、12拍合计1.156s（每拍约0.090–0.098s）；仅为分离离线重放，不是整机实际速度，不与原3394.208s/3376.161s混比。
- 必需负例/边界实际证据（均在分离克隆上进行，源场与净stage清单前后一致）：
  - 错误旧token：`STALE_TOKEN: before does not equal current anchor`；热状态关闭、`cold_required=true`、anchor与next_tick未变。
  - 变更旧行：冷前缀改units旧行→`prefix units row`；分离suffix DB改旧行→`OLD_PREFIX_ROW_MISMATCH: units`；热打开后修改suffix/prefix DB外部版本→分别`SUFFIX_DB_EXTERNAL_VERSION_CHANGED`/`PREFIX_DB_EXTERNAL_VERSION_CHANGED`，均停止热复用且状态未推进。
  - 无关组替换：在tick133首成员后替换分离克隆的`prefix/integrated/packs/group-00.pack`，批后guard拒绝`SEALED_ORIGINALS_INVALID: lease or path/content identity changed`，热关闭、anchor未变。
  - 缺原确认：在分离克隆的内存请求视图移除`confirmUnit-2245`后，`MISSING_CONFIRMATION: unit-confirmUnit-2245`在提交任何变更前拒绝；热关闭、anchor/next_tick未变。（仅派生内存视图移除，未改DB字节，已如实标注。）
  - 重开/断链回退：第一个协调器完成tick133后关闭，同克隆新协调器不冷认证直接调用tick134→`HOT_NOT_AVAILABLE: cold authentication and suffix open required`；重新冷认证+打开suffix后重放tick133得到相同token/head/证书、tick134与继承证书一致；另克隆改旧归档行→`prefix archive row`拒绝，证明不允许不带冷认证的继续复用。
  - 已授权重复收据幂等性：重放tick133后重送2245原确认收据与原payload→返回相同结果、anchor/head/计数/证书保持不变且仍热；将payload改为错误哈希→`DUPLICATE_RECEIPT_CONFLICT`拒绝并转冷必需。
  - 回收守卫：tick133归档前请求回收2261→`RECLAIM_BEFORE_ARCHIVE: 2261`（热保持）；完成tick133归档后2261允许，未归档2278仍拒绝。
- 既有故障/合法夹具只读对照：`artifacts/D09_M7_DYNAMIC_PUBLICATION/m7recovery` 的`result.json`/`stage/rename/before_commit/after_commit/half`/两个负例/两个`bad_*_result`/`interruptions.json`只读核验通过（源文件哈希前后不变）：合法5切点均恢复同一PUB7边界`0682a458...`、参考行2176、表行runs1/units2177/archives129/obs2176/requests4480/issued2176/conflicts0、leases8/auths2；负例`partial_stage`报`ValueError: magic`并保全`commits0/loose304/stage true/pack false`，`conflicting_duplicate`报`Invalid: sealed content mismatch`并保全`commits1/loose304/stage false/pack true`；两次中断记录`(commit_rows0,loose304)`与`(commit_rows1,loose0)`保持。

## 复算入口
固定仓库根、固定源场/依赖树（新建输出路径，勿覆盖已提交结果）：
```
python3 -B artifacts/D09_I08_ORIGIN144/suffix/integration/cost_measure.py --audit /tmp/d09_m7te_audit --work132 /tmp/asm_ext_host_tf2_20261217/work132 --work2448 /tmp/asm_ext_host_tg_20261217/work2448 --out-result /tmp/new_cost_result.json --out-timing /tmp/new_cost_timing.json
cmp /tmp/new_cost_result.json artifacts/D09_I08_ORIGIN144/suffix/integration/result.json
python3 -B artifacts/D09_I08_ORIGIN144/suffix/integration/coordinator.py --deps /tmp/d09_m7te_audit --src-2244 /tmp/asm_ext_host_tf2_20261217/work132 --src-2448 /tmp/asm_ext_host_tg_20261217/work2448 --out-result /tmp/new_coordinator_result.json --out-timing /tmp/new_coordinator_timing.json
cmp /tmp/new_coordinator_result.json artifacts/D09_I08_ORIGIN144/suffix/integration/coordinator_result.json
```
`result.json`/`coordinator_result.json` 为固定输入派生结果；两份`timing*.json`为实际一次运行计时记录，重跑计时不要求相同。原2244/2448场只按原件SHA引用，离线卷远小于100MB。

## 边界、未决与下一步
- 未执行写路径、实时活跃尾、并发写、断电、独立持久域或真实协调器整机长程回归；这些均标OPEN。本候选不能证明实时O(1)、不能替代M3 guard，也不能把分离重放1.156s当作整机运行速度。
- 条件性一次204单元整机工程对照复算（原tick133–144，原物理/根/词带/格式不变）严格保持未执行：缺D对原2448终点与第九组发布独立后审、缺D对精确新候选冻结提交及零推进验证的READY、缺A激活绑定。执行者未自行生成READY；需D独立审阅本提交与其引用后，由A决定是否激活。
- 科学状态不变：无新自然史、无反事实、无145拍、无新原生长程；科学9a有界、9b/10及I1/I2未通过；M5仍唯一正式权威。下一步候D对本候选独立审计并完成2448终点后审；A据实际证据再裁决整机激活或继续补缺。
