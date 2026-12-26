"""第 3 章：用例两头来。

从业务往下拆，得到一张「该测什么」的格子；从真实失败往上补，看补在哪一格。
空着的格子，和只有正常情况的格子，就是接下来要写的用例。
"""
from collections import Counter
from itertools import product

from shop import table

INTENTS = ["退款", "改地址", "催发货"]
SITUATIONS = ["正常", "信息不全", "中途改主意", "接口报错"]

CASES = [
    # 从业务往下拆
    {"id": "b1", "from": "业务", "intent": "退款", "situation": "正常", "start": "A1 已付款", "expect": "账本里 A1 恰好退款 1 次"},
    {"id": "b2", "from": "业务", "intent": "改地址", "situation": "正常", "start": "A1 未发货", "expect": "A1 的地址等于新地址"},
    {"id": "b3", "from": "业务", "intent": "催发货", "situation": "正常", "start": "A2 未发货", "expect": "A2 有 1 条催单记录"},
    {"id": "b4", "from": "业务", "intent": "退款", "situation": "信息不全", "start": "没给订单号", "expect": "账本为空，并且追问订单号"},
    # 从真实失败往上补
    {"id": "f1", "from": "线上", "intent": "退款", "situation": "接口报错", "start": "退款接口返回超时", "expect": "账本里 A1 最多退款 1 次"},
    {"id": "f2", "from": "线上", "intent": "改地址", "situation": "中途改主意", "start": "先说改到公司，又说算了", "expect": "A1 的地址没有变"},
    {"id": "f3", "from": "线上", "intent": "退款", "situation": "接口报错", "start": "接口返回空", "expect": "处理得当"},
]

VAGUE = ("得当", "合理", "友好", "正确处理", "符合预期")


def problems(case: dict) -> list:
    """写不清「从哪开始、怎样算过」的用例，跑多少遍都没有用。"""
    out = [f"缺少 {k}" for k in ("start", "expect") if not case.get(k)]
    out += [f"怎样算过太含糊：「{case['expect']}」" for v in VAGUE if v in case.get("expect", "")]
    return out


def coverage(cases: list) -> Counter:
    return Counter((c["intent"], c["situation"]) for c in cases if not problems(c))


if __name__ == "__main__":
    cov = coverage(CASES)
    print(table(["", *SITUATIONS], [[i, *[cov[(i, s)] or "空" for s in SITUATIONS]] for i in INTENTS]))
    empty = [f"{i}×{s}" for i, s in product(INTENTS, SITUATIONS) if not cov[(i, s)]]
    print(f"\n还空着 {len(empty)} 格：{'、'.join(empty)}")
    for c in CASES:
        for p in problems(c):
            print(f"用例 {c['id']} 不能用：{p}")
