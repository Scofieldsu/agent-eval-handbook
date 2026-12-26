"""第 7 章：多跑几次。

同一条用例，Agent 这次过了，下次不一定。跑一次的结论，很多时候只是运气。
"""
import math
import random

from shop import table


def wilson(passed: int, total: int, z: float = 1.96) -> tuple:
    """通过率的 95% 置信区间。次数少的时候也能用。"""
    p, d = passed / total, 1 + z * z / total
    mid = (p + z * z / (2 * total)) / d
    half = z * math.sqrt(p * (1 - p) / total + z * z / (4 * total * total)) / d
    return max(0.0, mid - half), min(1.0, mid + half)


def pass_at_k(p: float, k: int) -> float:
    """k 次里至少过一次：看上限，适合「试几次有一次对就行」的场景。"""
    return 1 - (1 - p) ** k


def pass_hat_k(p: float, k: int) -> float:
    """k 次全过：看稳定性，适合每次都会真的动手的场景。"""
    return p ** k


def wrong_winner_rate(p_old: float, p_new: float, runs: int, trials: int = 4000, seed: int = 3) -> float:
    """新版本真的更好，但各跑 runs 次之后，看起来没有更好（打平或更差）的概率。"""
    rng = random.Random(seed)
    draw = lambda p: sum(rng.random() < p for _ in range(runs))  # noqa: E731
    return sum(draw(p_new) <= draw(p_old) for _ in range(trials)) / trials


if __name__ == "__main__":
    print(table(["单次成功率", "5 次至少过 1 次", "5 次全过"],
                [[f"{p:.0%}", f"{pass_at_k(p, 5):.1%}", f"{pass_hat_k(p, 5):.1%}"] for p in (0.75, 0.9, 0.99)]))
    print()
    print(table(["跑出来的结果", "真实通过率大概在"],
                [[f"{a}/{b}", "{:.0%} ~ {:.0%}".format(*wilson(a, b))] for a, b in ((1, 1), (5, 5), (20, 20), (100, 100))]))
    print()
    print(table(["每个版本跑几次", "70% 提到 85%，却看不出更好"],
                [[n, f"{wrong_winner_rate(0.70, 0.85, n):.0%}"] for n in (1, 5, 20, 100)]))
