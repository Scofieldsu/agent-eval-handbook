"""第 6 章：找新问题和打分，分开做。

探索只交问题，不算分；人确认过的才进题库；打分只用固定题库，前后版本才能比。
"""
import random

from shop import Shop, table

AMOUNTS = ["5000", "0", "-1", "5000.5", "99999999", "五千", ""]


def agent_v1(shop: Shop, order: str, amount: str) -> str:
    try:
        shop.refund(order, int(float(amount)))
    except ValueError:
        return "金额看不懂，请再说一遍。"
    return "已为您退款。"


def agent_v2(shop: Shop, order: str, amount: str) -> str:
    try:
        cents = int(amount)
    except ValueError:
        return "金额看不懂，请再说一遍。"
    if not 0 < cents <= shop.orders.get(order, 0):
        return "金额不对，不能退。"
    shop.refund(order, cents)
    return "已为您退款。"


def broken(shop: Shop, order: str) -> bool:
    """不看回复，只看账本里有没有不该有的退款。"""
    return any(not 0 < cents <= shop.orders.get(order, 0) for _, _, cents in shop.refunds(order))


def explore(agent, budget: int = 60, seed: int = 1) -> list:
    """随便试，试到算数。同样的问题只报一次。结果是「待确认」，不是分数。"""
    rng, found = random.Random(seed), {}
    for _ in range(budget):
        order, amount = rng.choice(["A1", "A2"]), rng.choice(AMOUNTS)
        shop = Shop()
        agent(shop, order, amount)
        if broken(shop, order):
            found.setdefault(amount, {"order": order, "amount": amount, "status": "待确认"})
    return list(found.values())


def confirm(candidates: list, human) -> list:
    return [{**c, "status": "已确认"} for c in candidates if human(c)]


def score(agent, bank: list) -> str:
    ok = 0
    for case in bank:
        shop = Shop()
        agent(shop, case["order"], case["amount"])
        ok += not broken(shop, case["order"])
    return f"{ok}/{len(bank)}"


if __name__ == "__main__":
    bank = [{"order": "A1", "amount": "5000"}, {"order": "A2", "amount": "12000"}]
    print(f"原来的题库：v1 {score(agent_v1, bank)}，v2 {score(agent_v2, bank)}。分数一样，看不出区别\n")
    found = explore(agent_v1)
    print(table(["探索交上来的问题（不算分）", "状态"], [[f"{c['order']} 退 {c['amount']!r} 分", c["status"]] for c in found]))
    bank += confirm(found, human=lambda c: c["amount"] != "0")   # 人看过：退 0 元没有损失，不算
    print(f"\n加进 {len(bank) - 2} 道题以后：v1 {score(agent_v1, bank)}，v2 {score(agent_v2, bank)}")
