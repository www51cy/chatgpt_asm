"""历史更新规则 Phi: h_{t+1} = Phi(h_t, o_t)，h,o ∈ {0,1}。

全部 16 个二元真值表可用；另提供命名模式。
"""


def _tt_from_values(v00, v01, v10, v11):
    """按 Phi(0,0),Phi(0,1),Phi(1,0),Phi(1,1) 构造序号（bit 2h+o）。"""
    vals = [v00, v01, v10, v11]
    tt = 0
    for idx, v in enumerate(vals):
        tt |= (v & 1) << idx
    return tt


# 命名模式 -> 真值表序号
MODES = {
    "and_latch": _tt_from_values(0, 0, 1, 0),  # h AND NOT o（主见证；见过 o=1 即清零保持）
    "latch": _tt_from_values(0, 1, 1, 1),      # h OR o（是否发生过）
    "toggle": _tt_from_values(0, 1, 1, 0),     # h XOR o（奇偶/相位）
    # counter 在二元 h 上退化为带进位语义，见 counter_step
}


def phi(tt, h, o):
    """真值表查表。"""
    return (tt >> (2 * (h & 1) + (o & 1))) & 1


def counter_step(h, o, cap=8):
    """计数模式：h' = min(h + o, cap)。h 为整数，仅用于构件接口，不进二元枚举。"""
    return min(h + o, cap)


def all_truth_tables():
    return range(16)


def biessential_tables():
    """双自变量本质真值表：翻转 h 或翻转 o 均改变函数值（共 10 个）。"""
    out = []
    for tt in range(16):
        changes_h = any(phi(tt, 0, o) != phi(tt, 1, o) for o in (0, 1))
        changes_o = any(phi(tt, h, 0) != phi(tt, h, 1) for h in (0, 1))
        if changes_h and changes_o:
            out.append(tt)
    return out
