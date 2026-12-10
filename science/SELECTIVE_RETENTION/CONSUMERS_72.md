# C §72 — 固定570个加工来源后续消费者鉴别
2026-12-10；状态 NO_NEW_INCREMENT（限定路线结项建议，交A，不自动开启D/新计算）。开工及提交前HEAD 8855fb5a7773ece760edb9cd0b72df0e028e0f50。已读AGENTS 1c77472008298cc72f96b9fccbcb0389c4feb8ec、README、CHARTER、CURRENT f590c641b2cc7fb6cf35bdf170a2cacdf0f7a7bb、总HANDOFF 3fc0f61d634aa41a95d86cbe9ffa254b98f84d76、任务HANDOFF 3e13005d9f760f27e0b2406f3a257e723a698961、MANAGER_72 cb48505cde3a72af8ed986a36cb48fe50b9b50dc、manager72.json 6438fced4b3b539c89895909fae10e6528f06fb7、reproduce_manager72.py 8c78d7ee74133b89cddf395840ae6d205946644c。零机器step/fetch/restore、零反事实、零物理改动、零输入及地址扩搜。
## FACT — 实际计算
精确读取 artifacts/U1_FUTURE_STATE_CLOSURE/result_relay/runs68/base_u1/base_u1_events.json.gz blob59b111f982dde949f7128beb3817b40a21fb9f99，实际base64+DEFLATE解码，CRC32 502c8cfb 与gzip尾一致，ISIZE及解压长度5614597一致；未独立重算SHA256。严格复用A三事务与原谓词，570不同(uid,source.tick)，570均匹配源PC4 READ和写PC1 WRITE、源无soft且中间无READ/LOAD。写后至下一记录READ/LOAD或出生（较早者，开区间），所有570窗口均在写后第3拍结束于无soft READ/LOAD，未被出生截断。逐UID trace+flow筛选，结果：
|uid→child|固定源|源匹配|BRANCH|成功self WRITE|成功child WRITE|ALLOC记录|NEXT记录|READ/LOAD截止|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|4→5|175|175|0|0|0|175|175|175|
|5→6|191|191|0|0|0|191|191|191|
|6→7|204|204|0|0|0|204|204|204|
|total|570|570|0|0|0|570|570|570|
窗口内仅op0和op3，每组各n条；统计未逐一认证其先后或参数序列，不把ALLOC记录当新分配成功。实际事件实例：UID4 child5 source58204 PC4 ptr83 value1，write58208 PC1，截止58211；source58211 ptr53 value2，write58215，截止58218。无一窗口有WRITE候选（故亦无内容写守卫未知项）或relative BRANCH。结合A写前限定阴性，不存在本570来源在指定前后窗内的第二BRANCH或第二WRITE实际消费记录。不是完整状态依赖闭包；不把不同源视为统计独立样本。
## INFERRED / BOUNDARY
实读冻结 pool.py 3977419428dd35781f2e7ff950044406332961ae、local_flow.py a0da124dd492ad2910cdaaba88f25500a2371d2f、verify_transfer.py 3ec7dd8a3b1e8a1a2c1a232169d377eedf9a756a、validated_copy_leases.py af88627b210b18614f7db3022916ddf3ad8ecd57、cyclic_construction.py 360cb6d367a1fd0acdb299e8a72c2146eb99d62a、dataflow_leases.py 6eb00364a2a253f702a5cfb15791c5f28f34330e、bootstrap.py e2d04ef938c438e3a9f7cc3fb62a657cfd6f24a8、combined_trial.py abf93054bef8e3d31334ab155f234b06cf3cca4b、completion_entry.py f4200cbb11b841aa47d896d257a743f298722b81、exploration_entry.py 9b55afd454af945c9df252fb93a23c9ea022c37b、mutation_revival.py 8671fbaabf7cd2091a0da42e23a73f6dcdc45559。默认boundary_flag=false，ALLOC/持续pending复用及NEXT不直接消费reg作为数据或分支条件，NEXT arg2依赖mem而非reg。WRITE不清reg；下一READ/LOAD覆盖来源。门/取指保护/材料历史间接影响仍可能存在；已有validated及leases是原复制组织的反馈，不自动计作第二个独立贡献。未核全状态、所有阶段前像、其他源或跨出生间接路径，不推出全域不可达。无新独立消费者，合法干预切点、独立新旧验收端口、资源时序干预可行性均NOT_APPLICABLE（不虚构干预；已有自然旧复制端口保留）。无新因果计算授权。
## 复算（等价Python静态提取，实际本轮执行的是JS，以下未单独运行）
```python
import gzip,json,zlib
from pathlib import Path
p=Path("artifacts/U1_FUTURE_STATE_CLOSURE/result_relay/runs68/base_u1/base_u1_events.json.gz")
raw=gzip.decompress(p.read_bytes())
assert len(raw)==5614597 and zlib.crc32(raw)==0x502c8cfb
e=json.loads(raw)
for uid,ch,start,stop in [(4,5,58189,61664),(5,6,61668,64702),(6,7,64706,68244)]:
    tr=[x for x in e["trace"] if x["uid"]==uid]
    fl=[x for x in e["flow_events"] if x["uid"]==uid]
    soft={x["tick"] for x in e["soft_events"] if x["uid"]==uid}
    cs=[c for c in e["copy_checks"] if c["writer"]==uid and c["recipient"]==ch and start<=c["tick"]<=stop and c["actual_read"] and c["source"]["pc"]==4 and c["pc"]==1]
    from collections import Counter
    ops=Counter()
    for c in cs:
        s,w=c["source"]["tick"],c["tick"]
        assert any(x["tick"]==s and x["op"]==1 and x["pc"]==4 for x in tr) and s not in soft
        assert any(x["tick"]==w and x["op"]==2 and x["pc"]==1 for x in tr)
        assert not any(s<x["tick"]<w and x["op"] in (1,6) for x in tr)
        end=min([stop]+[x["tick"] for x in tr if x["tick"]>w and x["op"] in (1,6)])
        assert end<stop and end-w==3 and end not in soft
        ops.update(x["op"] for x in tr+fl if w<x["tick"]<end)
    assert ops=={0:len(cs),3:len(cs)}
    print(uid,ch,len(cs),ops)
```
RM1继承§71/72及K4/K5；RM2以真实消费者而非材料存续筛选；RM3据本限定阴性拒绝将共享寄存器的潜在双消费作为新机器构造依据。按§72停止，不扩窗、不换来源、不自动派发诊断。A裁决。科学8局部及9a有限证据不变，9b/10未证。未修改CURRENT/HANDOFF、冻结基座、原证据或候选。
