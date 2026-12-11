# §§146–149 原件补档与格式复验（A，零新增机器拍）
实际 raw 提交 e22cac2ef0c163863f850116a81b977c493c4a9c，输入 HEAD b154153b9d986c362d7d625d9cc35bbe1f71a89a。用户授权补齐缺失远端证据并纠正小 JSON 格式。冻结基座/科学代码/原逻辑清单不变，不重跑机器、不推 main、不强推、不合并 PR。
- §146：已有6件 raw 与本地逻辑SHA256及按规范重建的 Git blob 6/6相符（本次未重新全量下载这6件）；补齐节级清单。
- §147：本地原件6 OK/0 BAD；远端原件6 OK/0 BAD。
- §148：本地原件13 OK/0 BAD；远端原件13 OK/0 BAD。
- §149：本地原件6 OK/0 BAD；远端原件6 OK/0 BAD。
上述§147–149的25项远端验收以固定数据提交实际逐文件 base64 回读与已本地校验的传输字节精确相等、再依据本地逻辑 SHA256 校验建立；§148 ablation/attempts.jsonl.gz 已存在的不同压缩方式，实际解码14685字节、445对 attempt/done 全文及CRC一致，保留原blob，不回溯重压缩。§146—149双级 SHA256SUMS 逐字节一致。32个新增规范路径的Git树身份全匹配、实际路径读回；其中24个新传输对象全量回读，4个复用对照CSV精确对齐原blob，4个节级清单与运行清单逐字节一致。原派生CSV原字节补齐。
三件曾误存成gzip的小差分（§147 start-delta、§148 ablation-delta、§149 start-delta）经本地原件重建原gzip blob一致后改为明文路径，原逻辑哈希、历史Git提交不变；仅删除错误路径别名。§148 split.json 是约29MB的完整分叉检查点而非小JSON，按大检查点 gzip -9 -n 单独存 split.json.gz，清单仍列 split.json、解压后核验。恢复工作目录时需额外解压该文件。Bridge v3.3 raw_archive.py 的 BIG 集合未覆盖 split.json，本次使用已有 manifest/check 与手动显式例外及已验证传输流程，不宣称通用模块已自动支持分叉检查点或完整无人值守。直接DNS仍不可达；通过授权接口创建 blob、树、提交及 CAS 非强制更新，等效保护并发分支，不是本地 git fetch/rebase/push。
§146 verify146.py EXPECTED 明确绑定 q.SOURCE（§138对照），不应换成本轮哈希；本轮原件按 run146/SHA256SUMS 校验。保持既有科学证据与裁决，D独立审计仍待完成。本次补档范围仅§146–149，非全库历史审计。
