# WN1 v2 — 零机器拍预注册修订 · 结果（§56 step 1）

**结论一句话**：本步**只**产出对 WN1 原预注册的一次观测/证据层修订，用于闭合 D 的五个开工阻断；**零机器拍**（未构建引擎、未 step、未 fetch、未恢复、未搜索输入或门前像）。真实自然运行**仍禁止**，直到 D 对**本精确 v2 预注册提交**出具 `READY_TO_RUN`（`science/U1_WN1_PREFLIGHT_V2.json`）。

## 1. 任务与角色

- 科研任务：WN1 固定宽字符自然组织鉴别（§55 原预注册的观测层修订）。
- 角色：**Codex**（有界工程计算；不改冻结物理、不做科学裁决、不碰 CURRENT/HANDOFF、不改旧证据 / B·C·D 报告、不合并 PR）。
- 授权来源：A §56（提交 `0323c06`）——**只**授权零机器拍预注册修订。
- 物理 / 输入 / 授权 ID / 绝对运行目录：与 §55 **逐字一致，未改**（见 `PROTOCOL.md §1`、`SOURCE_IDENTITY.json`、`permission_manifest.json`）。

## 2. 交付物（本目录 `artifacts/U1_FUTURE_STATE_CLOSURE/wn1_v2/`）

| 文件 | 作用 |
|---|---|
| `run_wn1.py` | v2 运行器（顶层只导入标准库；引擎惰性导入；`real_main` 仅 D 准入后跑一次） |
| `test_wn1_v2.py` | 纯模拟测试（真实属性类型的 FakePool；走 `RunDriver.execute` 等入口等价 DI 路径；**不加载 engine**） |
| `unit_test.log` | 上列测试的完整日志（38 tests, OK） |
| `PROTOCOL.md` | v2 协议（含五个阻断的逐项修订说明、启动顺序、诚实边界） |
| `permission_manifest.json` | 固定许可清单（allowed / forbidden / stop / 诚实边界 / 修订映射） |
| `SOURCE_IDENTITY.json` | 静态源身份（119 镜像、15 类 MRO、`step_fn`、`profile_record`、tape 统计、原生类型表） |
| `PREREG.json` | 五个绑定文件的 sha256 + task/authz/run_dir（**不含自哈希**） |
| `RESULT.md` | 本件 |
| `SHA256SUMS` | 本目录全部产出的 sha256 清单 |

**复用而非重造**：关系行用 `engineering/interfaces/state_runtime.capture_relation_rows`（类型感知）；无损分段用 `engineering/interfaces/incremental_checkpoint.IncrementalCheckpointWriter`；全量边界用 `engineering/interfaces/checkpoint.capture_checkpoint`；CSV 用 `engineering/interfaces/streaming.CsvStreamWriter`。v2 不新造证据后端。

## 3. D 五个阻断 → v2 闭合（详见 `PROTOCOL.md §4`）

1. **关系恒 null** → 类型感知 `capture_relation_rows`，发出 `ancestry/child_pointer/validated_copy/program_lease/register_source` 带类型行；逐拍增删增量；`blocks` 另作原生 list 流。
2. **逐拍守卫** → 每拍重核 92 格合法域 / live / UID 与槽唯一 / 事件 key·arity·tick / 后缀单调 / cursor / 容量；缺流即 `EvidenceBreakage`（raise，非静默 null）。
3. **出生 checkpoint + 有界分段** → 增量 store（首拍 + 区间 + 无损 SHA 段）+ 每出生 tick 显式全量 checkpoint（同 tick 全部出生绑同一边界，`birth_index.jsonl`）+ 终态全量 checkpoint；单文件/卷 ≤ 100 MiB。
4. **首次异常守卫** → 保存最后合法边界 / 异常后部分节点 / 全量关系 / cursor / 失败 tick·ordinal，标 `PARTIAL`；不对 `_ran` 池做正常 capture；首因不被覆盖；退出非零。
5. **启动/身份顺序** → 先验 D gate（`READY_TO_RUN` + `audited_commit` 为 HEAD 祖先 + 固定文件 raw+git-blob 绑定）→ 合法目录 → `O_EXCL` 标记（构建前拒二次启动）→ 119 镜像 → 零拍构建引擎并复核 MRO/step_fn/profile/tape；预算/ordinal/tick 严格 `int`。

## 4. 纯测试结果（零机器拍，不加载 engine）

```
$ cd artifacts/U1_FUTURE_STATE_CLOSURE/wn1_v2
$ python3 -m unittest test_wn1_v2 -v
...
Ran 38 tests in 0.19s
OK
```

覆盖：无引擎导入（AST + `sys.modules`）、冻结常量、账本（拒 bool/跳号/复用）、gate（合法通过；错 verdict / 缺·多·空绑定 / 非祖先 / 脏树 / raw·blob 不符 / 缺 gate 全阻断）、预注册绑定、类型感知关系（set/dict 非 null）、逐拍守卫（非法 trit / live-无 / 缺流 / 错类型关系 / cursor / 重复 UID·trace / 容量）、端到端 DI（正常跑 + 双出生绑定 + 初始·终态 checkpoint + 证据索引 ≤ 上限；增量 store 复原终边界 `next_tick==9`；cap；无 live；异常 `PARTIAL` + 首因锁定 + 无终态 checkpoint + 非 ok endpoint；证据断裂停；重复启动拒；文件大小上限）。

## 5. 静态身份（零引擎，已实测）

- 镜像：**119 条，119 在位，0 缺失，0 不符**。
- 磁带（引用原 `wn1/input_tape.txt`）：60000 标量，64 不同标量，63 不同有效类，全 24-bit，**无末尾换行**，sha256=`5878da354a3d0cc1c78ae19c5b3e281b474aff7c63e2eab971746e2f5a082804`。
- 声明 MRO（15 类，首 `asm_core.bootstrap.BootstrapPool`，末 `builtins.object`）与 `step_fn=asm_core._bootstrap.state.candidate_step`、`profile_record` 全量见 `SOURCE_IDENTITY.json`。

## 6. 预注册内容哈希（`PREREG.json` 绑定五个文件）

| 文件 | sha256 |
|---|---|
| input_tape（引用原 wn1/input_tape.txt） | `5878da354a3d0cc1c78ae19c5b3e281b474aff7c63e2eab971746e2f5a082804` |
| protocol（PROTOCOL.md） | `e91b30c6eec648ba6cb0a75e181d69eac00ad152bbe510dfc8aaa7126516bb8e` |
| runner（run_wn1.py） | `ec6fbe1da3e87fb71ea763c080268ea5cb670b81fcff22883a4c4be24da8e1dd` |
| manifest（permission_manifest.json） | `3ddfd5bdd8a0e9b610414dce5c47c6e59b06ffbddea96c202e34fde4627f262c` |
| source_identity（SOURCE_IDENTITY.json） | `6adbe6b4f228ac3ee8a812f76e3494dca44fe10427b2fc75222348cee654e43a` |

`PREREG.json` 自身 sha256：`a85e3605531b7f8599c0552e26e4d5dad56c4d4063b0f1b71cb067614ef9457e`。D 在后续提交写 `science/U1_WN1_PREFLIGHT_V2.json` 时绑定 `PREREG.json` 本体与全部固定文件的 raw+git-blob，避免自指。

## 7. 诚实边界（保持 OPEN）

- 纯测试只证明**控制/证据层**逻辑，**不**证明引擎行为；不加载 `asm_core`/`bases`，不是真实运行的替代。
- 本 harness 只管控经其入口的调用，非任意外部程序 / OS 篡改的沙箱；删除运行目录 / 标记属 OS 级动作，在承诺之外。
- 门阶段前像 / 实际取指原字若只能由边界推导，标 **DERIVED / UNKNOWN**，禁称 DIRECT；不做门前像搜索。
- 非干扰、真实阶段捕获、实际恢复、异常部分副作用封存保持 OPEN；旧 OPEN 不因路线切换消失。
- **本步零机器拍；真实自然运行仍禁止，直到 D 对精确 v2 预注册提交出 READY_TO_RUN。**

## 8. 完整可复算命令（纯，无引擎）

```bash
cd /root/chatgpt_asm/artifacts/U1_FUTURE_STATE_CLOSURE/wn1_v2
python3 -m unittest test_wn1_v2 -v
python3 -c "import run_wn1 as w, json; print(json.dumps(w.static_source_identity(), ensure_ascii=False, indent=2))"
python3 -c "import run_wn1 as w; p=w.verify_prereg_binding(); print('prereg binding OK', p['task'], p['files'])"
python3 -c "import run_wn1 as w; print('tape', w.tape_identity()); print('mirror', w.mirror_identity())"
sha256sum -c SHA256SUMS
```
