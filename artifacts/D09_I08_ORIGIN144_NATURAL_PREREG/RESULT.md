# D09 I08 自然计算预注册启动核验结果（A，零自然拍）

## 一句话结论

**A 核验完成：D 独立复核 `b9c730c7` 已把 F4 更新为 PASS（限域合成）、整机整体为 PASSED（限域合成）；A 已核对实际启动差异、原始根/词带身份并冻结自然协议，但冻结候选代码仍以 `WAIT_D`/仅夹具 `advance`/`index<=4352` 阻断自然推进，故本轮零自然拍、原根零推进、不签发执行授权。**

## 依据与绑定

- D F4 复核：`science/D09_I08_F4_RECOVERY_REVIEW/AUDIT.md`，提交 `b9c730c7f78a70483ff6e81e814715c6644e4626`，SHA256 `dcf243eafd6293c8906ff9203eea98c82522066a4af385b1f72a85b637b6afed`。
- F4 补测包：`artifacts/D09_I08_F4_RECOVERY/`，提交 `e59924061cd53a9b35e4b48be8e57692229b7538`。
- 正式主对象：提交 `024353bb667f4e8095b891dfdd3602b0acfd49c2` 的 D04 整机 + 有界驻留有限历史（`artifacts/D09_I08_ORIGIN144/`，继承 `ba594054` 与 `1cd87301`）。
- 本包冻结协议与机器可读参数：`PROTOCOL.md`、`protocol.json`。
- 只读启动核验：`startup_verify.py` → `startup_verified.json`（`all_cross_checks_pass: true`，72 项检查，`naturalUnits: 0`）。

## 启动核验要点

1. **新原根**：`86926d72c434fb5a4b561583eb585027e05554fc067ef7c5e22a61cfcb5a1d13`，2079 字节 = 64 字节头（machine.js 哈希 `c21372a9…` 解码 + 词带 SHA `85d4f67d…` 解码）+ 479 字节规范状态（SHA `5e1961e0…`）+ 3×512 字节驻留历史（仅槽 0 字节 0 = 1）。运行身份：engine `10c50360…`（由 machine 哈希、`metered/engine.js`、`metered/rom.js` 复算一致）、journal `2cf7519b…`（`long/bridge.js` SHA）、run `I08-origin-v1`、tape `85d4f67d…`。
2. **旧根关系**：旧 D04 `d04_origin_root.json`（SHA `a13d7ab2…`，engine `268a4482…`、journal `6afba19e…`、run `D04-origin-200-v1`）内嵌 479 字节状态与新根状态逐字节相同（`5e1961e0…`），但根表示/身份不同；旧根不是自然启动根。
3. **原词带**：`d04_origin_tape.le21.gz`（SHA `cdee7601…`）解压 205,464 字节（SHA `85d4f67d…`），68,488 个 3 字节小端标量、25 个不同值、65..128512、无 ABSENT、全部合法 Unicode 标量。
4. **初态**：`long/origin.json` 图像 2079 字节与根摘要一致；`long/result.json` 原根 `u=a=v=0`、unit/archive `0574eb1c…`、`naturalUnits=0`；`metered/admission.json` 标量 68,488、`neededUnits=1164296`、`usedNaturalUnits=0`、`execution=NOT_AUTHORIZED`。
5. **预算/终点/分段**：正常窗 1,164,296 单元 + 1 次 EOF 准入（索引 1,164,297，物理窗合计 1,164,297）；采用已审 `B=272` 单元（16 拍）分段：4,280 满段 + 正常尾 136 / 含 EOF 尾 137；D04/D05 备忘的 4352 单元/段仅作设计政策参照，不是本次运行政策；外部接收上界仅作政策限，执行前仍须宿主资源预检。
6. **观察/恢复/停止**：全状态+事件+回执+观察覆盖逐单元确认；缺观察/冲突/链不符/资源不足/双写者立即停止并保全原件，不造 EOF、不重试、不续跑；保留 D F4 列明的全部显式外部边界（I1、真实挂载级 ENOSPC/EROFS、多主机/网络文件系统、不可信检查点完整语义、M5 密字路径未适配 4352、吞吐/部署未认证等）。
7. **端口标记回退**：沿用 `F4-PORT-FALLBACK-BOUNDED-ACCEPTANCE`，自然运行须统计触发次数并单独报告其科学效应，不声称等价。
8. **实现阻断**：`long/bridge.js:43` `A(!natural,'WAIT_D')`、`long/ledger.py:98` 仅允许 `mode=='fixture'` 的 `advance`、`metered/worker.js:16` `A(index<=4352)`；因此不得在冻结候选上直接跑自然单元。

## 本轮动作与边界

- 仅新增本预注册包与更新 A 拥有的 `HANDOFF.md`/`CURRENT.md`；未改动 `artifacts/D09_I08_ORIGIN144/` 冻结证据、旧审计记录、冻结物理/候选；零自然拍、零 204/145、零部署、原根零推进；M5 唯一正式权威；9a 有界、9b/10 未过。
- 下一步（候另行实施/授权）：基于本协议另冻结派生自然运行器 → 独立 D 审计 → A 资源预检与正式执行授权 → 才可从 `86926d72…` 原始根启动固定物理自然计算，并按代分开报告材料填入、同值历史贡献、交付与后继实际消费。
