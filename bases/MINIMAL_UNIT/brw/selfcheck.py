"""brw.selfcheck — 最小单元能力自证：运行即验。

用法：
    python -m brw                 # 等价于 python -m brw.selfcheck
    python -m brw.selfcheck

只覆盖包内可实现的最小单元能力，纯 stdlib、零外部数据、零文档；
退出码 0 = 全绿，1 = 有失败。任一断言坏掉，这一跑就会当场变红。

范围声明：本自检只证「最小单元自身能力」；26 类 / 895 / 318 等结构数据
不在包内，也不在此验——`ALL PASS` 不等于结构科学已验。
"""

from __future__ import annotations

import inspect

from . import cell, channel, history, kernel, runtime, verifier, witness


def _row(name, ok, detail=""):
    return {"check": name, "ok": bool(ok), "detail": detail}


def run():
    """跑全部最小单元能力自检，返回 [{'check','ok','detail'}]。"""
    rows = []

    # ① L1 单元代数：规则全集与强弱分类
    c = cell.verify_counts()
    rows.append(_row("L1 规则全集 = 729", c["n_rules"] == 729, c["n_rules"]))
    rows.append(_row(
        "L1 强36 / 弱252 / 非强216",
        (c["strong"], c["weak"], c["weak_nonstrong"]) == (36, 252, 216),
        (c["strong"], c["weak"], c["weak_nonstrong"])))
    rows.append(_row(
        "L1 强 ⇔ 双置换(S3×S3)",
        c["strong_iff_both_permutations"],
        c["subgroup_order_dist"]))

    # ② 通用 n 三谓词核：闭式公式 == 穷举
    for n in (2, 3):
        v = kernel.verify(n)
        rows.append(_row(
            f"L1 通用核 n={n}：公式==枚举 (P/R/U)",
            v["match"], (v["P"][0], v["R"][0], v["U"][0])))

    # ③ 运行体：δ 精确不变量 + reset 正交纪元线
    a, b = runtime.Cell(0), runtime.Cell(1)
    ds = set()
    for o in (0, 1, 0, 1, 1):
        a.update(o)
        b.update(o)
        ds.add(a.delta(b))
    rows.append(_row("L2 δ 精确不变量（不衰减）", len(ds) == 1, ds.pop()))
    rows.append(_row(
        "L2 reset 无事件参数（正交纪元线）",
        "o" not in inspect.signature(runtime.Cell.reset).parameters,
        "reset(self)"))

    # ④ L2 历史：16 真值表 + 双本质表
    rows.append(_row(
        "L2 全 16 二元真值表",
        list(history.all_truth_tables()) == list(range(16)), 16))
    rows.append(_row(
        "L2 双本质表 = 10",
        len(history.biessential_tables()) == 10,
        history.biessential_tables()))

    # ⑤ L2 时序见证：主见证 + 全域 campaign
    _, w = witness.primary_witness()
    rows.append(_row("L2 n=3 主见证存在", w is not None, w))
    legal, pairs, hit = witness.campaign()
    rows.append(_row(
        "L2 campaign 命中 > 0", hit > 0,
        f"legal={len(legal)} pairs={pairs} hit={hit}"))

    # ⑥ L3 两相位组合：强规则 + A'/B' 门 + 16 词划分
    ch = channel.PairChannel(upstream=(0, 1), downstream=(0, 1))
    rows.append(_row("L3 强规则 = 36", channel.NRULES == 36, channel.NRULES))
    rows.append(_row("L3 A' 全轨迹 total", ch.contract_A(), True))
    rows.append(_row("L3 B' 种子单射", ch.contract_B(), True))
    # 16 词划分随下游规则真变化（证明逐个词算、非常数），且标签为规范 canon
    b1, _ = channel.PairChannel((0, 1), (0, 1)).output_partition(2)
    b2, _ = channel.PairChannel((0, 1), (0, 3)).output_partition(2)
    canon_ok = set(b2) == set(range(len(set(b2))))
    rows.append(_row(
        "L3 16 词划分按规则真变化(非常数)·规范 canon",
        (len(set(b1)), len(set(b2))) == (1, 3) and canon_ok,
        f"(0,1)->{len(set(b1))}块 (0,3)->{len(set(b2))}块 canon={canon_ok}"))

    # ⑦ L3 结构裁决机：格式/范围/形状门必须真拦截
    cls = [tuple(range(16))] * 26
    f0 = verifier.verify((9, 9), (0,), (0,), 0, cls).code == "V-F0"
    f3 = verifier.verify((1, 3), (0, 1), (0, 1), 26, cls).code == "V-F3"
    try:
        verifier.verify((1, 3), (0, 1), (0, 1), 0, cls[:25])
        shape_gate = False
    except ValueError:
        shape_gate = True
    rows.append(_row(
        "L3 裁决机 格式/范围/形状 门真拦截",
        f0 and f3 and shape_gate,
        f"bad-split={f0} bad-target={f3} bad-shape={shape_gate}"))
    # ACCEPT 代码路径（冒烟：自反构造，非真实 26 类）
    _, term = verifier._rail_eval((0, 0), (1, 3))
    cls_accept = [verifier._canon(list(term))] * 26
    va = verifier.verify((1, 3), (0, 0), (0, 0), 0, cls_accept)
    rows.append(_row(
        "L3 裁决机 ACCEPT 代码路径(自反冒烟·非真实26类)",
        va.accepted, va.code))

    return rows


def main():
    rows = run()
    allok = all(r["ok"] for r in rows)
    width = max(len(r["check"]) for r in rows)
    for r in rows:
        print(f"  [{'PASS' if r['ok'] else 'FAIL'}] "
              f"{r['check']:<{width}}  {r['detail']}")
    print("-" * 64)
    n_pass = sum(r["ok"] for r in rows)
    print(f"  {'ALL PASS' if allok else 'SOME FAIL'}  ({n_pass}/{len(rows)})")
    print("  范围：仅最小单元自身能力；不含结构数据(26类/895/318等)")
    raise SystemExit(0 if allok else 1)


if __name__ == "__main__":
    main()
