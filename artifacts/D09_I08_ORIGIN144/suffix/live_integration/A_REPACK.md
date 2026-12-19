# 2026-12-18 A 裁决 · V2 零推进资格限定接受

输入 fbc2bce2fd65cf05e6ab8a41eb48e8813dff73e2。冻结本次受审入口和候选，结束重复资格测试。[外场记录](v2_qualify/RESULT.md) · [程序](verify_repack.py) · [复算结果](repack.json)。

## 外场事实与经理核查

d282-run 在 2244/v4620 两次 qualify 输出一致，四棵输入树保持，未走 run。A 核对交付清单 7/7、入口和依赖绑定，另跑 check_cuts.py 与交付逐字节相符。外场耗时仅代表资格测试。A 未在外场重做 qualify。

## 检验第九组能否精确再发布

从 M5 原 root、2448 原账本及 group-08 提取已封存行、观察和清单，使用原归档及动态发布程序在临时目录重新压缩 2177–2448 共 16 段。各段锚点对账本，后 12 段另对独立存放的原件、204 对行与观察摘要及 packSegment 记录。操作 token 沿用原记录。两次运行输出相同。272 行、272 观察、304 个包内对象，28,678,472 字节整包全等，发布记录及摘要与原库一致。

- pack SHA256 `6499246edbf92071fc93aa65c6b5a11544efbb12f47080e4cb87766afb813771`
- publication `6d474ed24b26bab8d9508ed2d236d09b0aa8bfa8f2939d8457b4afab28cbe4fa`

反证仅翻转末段 gzip 时间戳一位。解压行和末端锚点相同，包摘要改变。V2 分段比较拒绝，另将变更后的承诺送入发布比较也被拒绝。必须保持物理字节核验。此处使用历史输入，未证明实际执行会生成相同行、观察、token 或相同耗时。无新增参考、推进或权威事务。

## 复算

在仓库根使用原 M5 包，需具备 m7tg_2448 原件。

```sh
python3 -B artifacts/D09_I08_ORIGIN144/suffix/live_integration/verify_repack.py . /path/to/ASM_M5_ORIGIN128_complete_CORE.zip > /tmp/i08-repack.json
cmp /tmp/i08-repack.json artifacts/D09_I08_ORIGIN144/suffix/live_integration/repack.json
```

## 转独立 D

1. 对 27ee7aebeece421f336728a28b19ae16e36f2823 的 2448 终点及第九组做独立后审。
2. 对 1efd0d2dcf8a0b1e2438dd266a2a99172f282613 的 V2 入口（SHA256 cd4cb64c7d3b239741d54b19e2a8036f07d6c81d6f359088ae06209768e1d1b1）、真实批量守卫（a5d9f501235d907e57b6f7186ea11232a4be3f172b3a9514d24cf919ec420c78）与 fbc2bce2 资格原件判定 READY。核查未来参考隔离、跨拍前缀、确认前核对、收据、资源及失败保全。

两项独立结论齐备且通过后，A 按[原授权](../EXTERNAL_AUTHORIZATION.md)实核宿主、身份和资源，再决定激活唯一 2245–2448 工程比较。保持 M5 权威，9a 有界，9b/10 未通过。
