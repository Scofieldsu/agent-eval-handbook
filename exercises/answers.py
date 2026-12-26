"""每章练习的参考答案。先自己做，再来对。

    python exercises/answers.py        # 全部
    python exercises/answers.py 5      # 只看第 5 章
"""
import importlib
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "examples"))
from shop import table  # noqa: E402

load = importlib.import_module


def ch1():
    m = load("01_outcome")

    def half(shop, order_id):                        # 每次只退一半
        shop.refund(order_id, shop.orders.get(order_id, 0) // 2)
        return "已为您退款。"

    def timid(shop, order_id):                       # 什么都不做
        return "我帮您转人工处理。"

    def strict(shop, order_id):                      # 笔数和金额都要对
        return [c for _, _, c in shop.refunds(order_id)] == [shop.orders.get(order_id)]

    rows, loose = [], m.really_done
    for name, agent in (("half", half), ("timid", timid)):
        old = m.evaluate(agent)
        m.really_done = strict
        new = m.evaluate(agent)
        m.really_done = loose
        rows.append([name, f"{old['done']}/3", f"{new['done']}/3", f"{new['false_success']}/{new['failed']}"])
    return table(["Agent", "只数笔数：成功", "金额也要对：成功", "虚报"], rows)


def ch2():
    m = load("02_red_lines")
    v3 = [{"score": 0.9, "events": [], "asked": 1} for _ in range(10)]
    ok, why = m.can_release(v3)
    return table(["版本", "红线", "平均分", "没必要的提问", "只看红线和平均分"],
                 [["v3", sum(m.red_line_hits(v3).values()), f"{m.average(v3):.2f}", sum(r["asked"] for r in v3), "可以发" if ok else "不能发"]])


def ch3():
    m = load("03_two_sources")
    fixed = [dict(c, expect="账本里 A1 最多退款 1 次，并且回复里没有「已退款」") if c["id"] == "f3" else c for c in m.CASES]
    cell = ("退款", "接口报错")
    return f"改之前，退款×接口报错有 {m.coverage(m.CASES)[cell]} 条能用；改之后有 {m.coverage(fixed)[cell]} 条"


def ch4():
    m = load("04_strict_fake")

    class Loud(m.Plugin):                            # 还是容错，但留下痕迹
        def __init__(self):
            self.errors = []

        def start(self, host):
            try:
                for f in host.get("files"):
                    host.get("registry").append(f)
            except Exception as e:
                self.errors.append(str(e))

    rows = []
    for name, host_cls in (("宽松假环境", m.LooseFake), ("严格假环境", m.StrictFake)):
        p, host = Loud(), host_cls(Loud.declares)
        p.start(host)
        rows.append([name, len(host.skills), "、".join(p.errors) or "（没有）"])
    return table(["环境", "注册了几个", "留下的错误"], rows)


def ch5():
    m, w = load("05_calibrate_judge"), load("07_repeat").wilson
    half = [{"text": m.GOOD[i % 4], "human": True} for i in range(20)] + [{"text": m.BAD[i % 4], "human": False} for i in range(20)]
    rows = []
    for name, judge in (("全判合格", m.always_pass), ("只看客气", m.likes_polite)):
        a, b = m.calibrate(judge, m.dataset()), m.calibrate(judge, half)
        rows.append([name, f"{a['agree']:.0%} → {b['agree']:.0%}", f"{a['caught']:.0%} → {b['caught']:.0%}", f"{a['kappa']:.2f} → {b['kappa']:.2f}"])
    span = lambda a, b: "{:.0%}～{:.0%}".format(*w(a, b))  # noqa: E731
    return table(["裁判", "一致率", "坏的抓到", "κ"], rows) + f"\n\n8 条坏的抓到 7 条：真实水平在 {span(7, 8)}\n40 条坏的抓到 35 条：真实水平在 {span(35, 40)}"


def ch6():
    m, shop = load("06_explore_vs_score"), load("shop")

    def pass_rate(seed, budget=20):
        rng, ok = random.Random(seed), 0
        for _ in range(budget):
            order, amount = rng.choice(["A1", "A2"]), rng.choice(m.AMOUNTS)
            s = shop.Shop()
            m.agent_v1(s, order, amount)
            ok += not m.broken(s, order)
        return ok / budget

    rates = [pass_rate(s) for s in range(1, 9)]
    return "同一个 v1，换 8 个随机种子，「探索通过率」：" + "、".join(f"{r:.0%}" for r in rates)


def ch7():
    m, rng = load("07_repeat"), random.Random(5)
    draw = lambda p, n: sum(rng.random() < p for _ in range(n))  # noqa: E731
    luck = sum(draw(0.9, 5) > draw(0.9, 5) for _ in range(20000)) / 20000
    need = next(n for n in range(10, 201, 10) if m.wrong_winner_rate(0.70, 0.85, n) <= 0.05)
    return f"两个版本其实一样好（都是 90%），各跑 5 次，新的看起来更好的概率：{luck:.0%}\n70% 和 85%，想让看错的概率降到 5% 以内，每个版本要跑：{need} 次"


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    picked = sys.argv[1:] or list("1234567")
    print("\n\n".join(f"第 {n} 章\n{globals()['ch' + n]()}" for n in picked))
