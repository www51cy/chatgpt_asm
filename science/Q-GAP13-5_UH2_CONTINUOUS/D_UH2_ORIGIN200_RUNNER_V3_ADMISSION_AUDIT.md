# D 独立科学审计 · UH2原始开局长程运行器v3

日期2026-12-27。受审远端 main **4565eb4327f234b3a49447906ec9a0302ba6f152**，相对 b438a37b2bacd689efe6c0523d55033395123dbb 4提交/13变更；全部13最新版文件按远端Blob回读校验。角色D，实际独立只读审计；不改动受审物理/代码/原始证据/授权/当前地图，不创建正式claim，不授权执行任何新机器转移，不使用其他代理。

**裁决：BLOCKED_NOT_ADMITTED。** 源码工程修复可限定接受；原始开局68488次机器转移不准入。独立验证已确认实际门控、根身份及失败证据的阻断性缺陷。此报告不是正向D准入凭证。

## 一、已独立复现/限定正证

- v3 runner SHA256 7acb5d1c2855fb9380ae7e774beed1668741c1d28c4845184e0313a557930a65；远端v3预检SHA256 964a5e44f1445874dc11b6d7d499a2af4057af64bbafb13f3c3ded09f1cd41d0。PYTHONHASHSEED 17/314独立执行公开预检，11负控及first fake-step failure回执逐字节与远端一致。原根规范SHA e941beb38a11d2e982d01ee6ea7f766b7c52b25b011717a77772fbbd7309c75e，tick/cursor0、68488原词带、固定unified；实查 FROZEN 字典13项文件哈希锁（报告声称18项冻结锁，不应将其他断言计为文件）。
- 独立[验证程序](verify_uh2_origin200_v3_independent_audit.py)、[结果](uh2_origin200_v3_independent_audit_result.json)双seed字节同SHA256 cf52cbbb612098b75a97c2dd87616b31dbdad1a3cc7c43694992225e7781b535；全程profile guard禁止u1r step/advance/evolve/prepare等入口，0原生。
- 独立新增成功侧宿主测试：由已锁定的JCC1b 10原始真实事件/11检查点、原SHA256SUMS/回读清单提供已记录返回值，在临时目录仅内存patch runner的root/budget/segment与check_static（10拍/4段拍，非实际原根或正式准入，且回调只读旧原件，绝不调用物理步进）。真实执行runner的保存→语义校验→verified→分段mirror→本地/镜像audit→最终回执链，得10/10、470事件字段、3段，终点原件SHA c83874dd161d4fcb70e74d0b717b83fcd5aa5d4355d4a593ad15c98994472675，双份audit完全一致。该测试填补v3原先成功侧接口未验，但不等于68488拍、不等于实际远端主机或原始开局。
- packed短样本压缩量6760 vs 14093字节、节省7333字节、终点相同，两个seed在本宿主复现。直接复算packed result SHA f451d762b3090395f1c60bda99527fcb496b0e5372fb3673d0db50a927f87177，远端9f69e24b…；差异仅INDEX及resume头。本机gzip mtime0 OS header=03；唯将压缩第9字节规范为FF（零起始索引，压缩载荷不改）即远端结果9f69e24bc7d51a4f575c314db9d87188856998976c58718fe5a121785691531b逐字节复现。此为跨宿主gzip头差异解释，不是物理差异。packed布局仅作为比较性证据，不进入唯一正式raw接口。

## 二、阻断项与可复算反证

| ID | 等级 | 实测及边界 | 修订验收 |
|---|---|---|---|
| D1 | BLOCKING | validate_authority接受任意自造形状文件：reviewed_commit=全0、d_audit_commit=全1、非真实host字符串仍valid。未核对提交/回执来自受信远端，host只字符串相等。只在临时夹具验证，无真实授权。 | 必须绑定真实审计提交、实际来源回读/信任锚、用户明确授权原件摘要、真实宿主身份与唯一实验ID；伪提交/假宿主拒绝；不能自签或只验JSON形式。 |
| D2 | BLOCKING | **完全同一D/user fixture文件**，仅更换四个任意CLI路径，两次真实进入run_authorized至无原生fake callback（2次），分别生成双claim和attempt。路径局部O_EXCL不等于同一授权一次性。且两份位于同一设备；两本地路径不等于跨宿主远端。 | admission必须绑定唯一不可变run-ID、规范路径及受信共享的全局原子领取；重复路径变更、跨宿主/并发/断线拒绝，验证唯一真实远端及回读。 |
| D3 | BLOCKING | 实际构造远claim父路径为普通文件，local claim成功，remote claim FileExistsError；未进入try，未生成任何失败回执，0 callback。首次fake失败本地attempt已写、远端无该attempt（只在段末镜像）；本地损失后远端不能证明未知尝试内容。 | claim两阶段异常统一审计，已消费字段如实记录，失败回执持久化及外端确认；明确未封段证据与远端救援/损失边界，严禁重跑。 |
| D4 | BLOCKING | 以模拟disk_usage 3GiB（大于2GiB reserve但小于9.546GB声明预算），实际门控仍进入fake callback；没有按照总预算准入，同设备双写也未分账。bytes_written只计算本地逻辑字节且段后检查，不包含镜像/真实分配；超内部4MiB的返回证据没有保存路径，须证明有界或保证应急留存。 | 单/双设备真实空间、配额、镜像/元数据、时间/传输以及每拍前预算校验，资源不足拒绝；超限、ENOSPC、部分写、远端失联均持久化已返回原件或明确丢失/隔离，且不自动重启。 |
| D5 | BLOCKING for packed-chain claim | packed首清单把原始UH2根 e941beb3…（68488词带）直接接到JCC1b首event。真实JCC1b根fff0cbb…（10词带），真实event.before=397143ba…，原始UH2根digest=4bd77a2f…，不等。独立verify_event从原始根读首事件明确拒绝“before digest”。packed的verify仅查self hashes、tick、后像可恢复，未核对event.before与真实根或每一事件与相邻检查点。 | packed仅保留短样本压缩测量；撤销其“原始根→JCC1b完整链”结论；若作为可接受归档必须绑定实际JCC1b根、逐条前/后态语义和外部头。正式raw接口已选定，无需另造并行平台。 |

D1/D2均用临时valid-shaped测试文件且只调用fake callback；并未签发真实授权或执行任何机器拍。D4模拟free报告，不宣称宿主真实只余3GiB。D3已实际触发host-side failure，结论不外推其他故障；断电、远端传输和跨宿主唯一运行仍待验。D5真实原始根及真实JCC1b首事件均取自旧原件，反证非推断。

## 三、最终裁决

1. 维持冻结物理/原始根及已经消耗的一次性授权。原始输入68488提议预算仍未批准。不得启动原始开局/进一步原生step，不发正式ADMIT。
2. A工程最短补齐D1–D4，在唯一正式raw接口上重做已归档成功侧/失败侧及真外端claim、资源准入负控，不新增候选/原始词带或其他静态物理，不继续平行packed研发。D5只纠正证据和必要归档核验。
3. D复审确切修订提交及真实受信host/remote claim交易后，才可能签发正向限定准入；仍须用户明确的新一次性授权。禁止用“valid-shaped文件”替代授权。
4. 本轮真实机器能力增量0；GAP13/U10/共同Φ OPEN，S01不变，9b/10未通过。实际自然生命周期仍未验证。D审计仅写本文件及程序和结果；不代A改CURRENT/HANDOFF。
