# M3 复算

从仓库根运行，Python 非 `-O`、Node 可用、Linux 支持读租约，且使用可信独占、尚不存在的全新工作目录。固定 M1 原件及 D04/D09 原源码按输入 HEAD 继承；旧源码、物理、观察器不改。以下每条严格串行；`--m2-reference` 只增加一条同宿主 M2 参照臂用于相对耗时，不是重复 M2 科研。全程固定合成 68 单元，不授权自然运行、扩窗或部署。

```sh
sha256sum -c artifacts/D09_MULTITICK/SHA256SUMS
sha256sum -c artifacts/D09_MULTITICK/REVIEW_SHA256SUMS
(cd artifacts/D09_M3/raw && sha256sum -c SHA256SUMS)
python3 -B engineering/d09/multi/evidence.py artifacts/D09_MULTITICK
python3 -B engineering/d09/m3/benchmark_m3.py /tmp/m3-reproduce --m2-reference
python3 -B engineering/d09/m3/faults_m3.py /tmp/m3-reproduce
```

`benchmark_m3.py` 复用 M1 原 227 操作驱动、原无观察 unit 及原 `verify.py`，用 `StreamingResident` 跑满 68 次真实 advance；要求 `verified.json` SHA 等于 `91b0f45f651bbe0a1e6473805e93cb404a9a617968eee9236f69132f9f53e899`，写出 `m3_arm/{measured.json,profile.json,verified.json}`、`benchmark_summary.json`（可选 `m2_reference/`）。`faults_m3.py` 只在完成臂与固定前缀 17 的临时副本上运行，不追加机器单元，写出 `faults.json`（含租约破坏/替换、归档/观察失效、DB 篡改、冲突、资源上限、尾恢复三切点与后继单元 19）。

原始输出已随包保存于 `artifacts/D09_M3/raw/`（同名文件与 `SHA256SUMS`）。计时随宿主、文件系统与缓存变化，不将本轮 Node v26.13.0 与历史 M2 的 Node v22.16.0 直接比较；不承诺固定倍率。活动 spool/stage/temp、流式批与 256 MiB RSS 为可执行上限；压缩档案、观察原件、DB 与 O(U) 元数据增长不宣称任意 N 有界。经理结果不代替独立 D 复审。
