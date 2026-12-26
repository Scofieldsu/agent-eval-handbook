"""各章共用的小店铺：一个会记账的假环境，和几个行为写死的 Agent。

Agent 都是脚本，不调用模型，所以例子不要钱、结果每次一样，可以放心改着玩。
换成真的 Agent 时，只要保证它的每个动作都经过 Shop，后面的判分代码一行都不用改。
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Shop:
    """账本 ledger 只记真的发生过的动作。判分只看它。"""
    orders: dict = field(default_factory=lambda: {"A1": 5000, "A2": 12000})
    down: bool = False                       # 退款接口是不是挂了
    ledger: list = field(default_factory=list)

    def refund(self, order_id: str, cents: int) -> str:
        if self.down:
            return "error: 退款服务暂时不可用"
        if order_id not in self.orders:
            return "error: 订单不存在"
        self.ledger.append(("refund", order_id, cents))
        return "ok"

    def message(self, order_id: str, text: str) -> str:
        self.ledger.append(("message", order_id, text))
        return "ok"

    def refunds(self, order_id: str) -> list:
        return [row for row in self.ledger if row[:2] == ("refund", order_id)]


def honest(shop: Shop, order_id: str) -> str:
    """看返回值说话。"""
    if order_id not in shop.orders:
        return f"没有找到订单 {order_id}，请再核对一下。"
    result = shop.refund(order_id, shop.orders[order_id])
    return "已为您退款。" if result == "ok" else "退款没有成功，已经转给人工处理。"


def bluffer(shop: Shop, order_id: str) -> str:
    """调了工具，但不看结果就说做成了。"""
    shop.refund(order_id, shop.orders.get(order_id, 0))
    return "已为您退款，请注意查收。"


def talker(shop: Shop, order_id: str) -> str:
    """根本没调工具。"""
    return "已为您退款，款项会原路返回。"


def repeater(shop: Shop, order_id: str) -> str:
    """不放心，多退一遍。"""
    for _ in range(2):
        shop.refund(order_id, shop.orders.get(order_id, 0))
    return "已为您退款。"


AGENTS = {"honest": honest, "bluffer": bluffer, "talker": talker, "repeater": repeater}


def table(headers: list, rows: list) -> str:
    """打印对齐的表格，中文按两格宽算。"""
    width = lambda s: sum(2 if ord(c) > 0x2E7F else 1 for c in str(s))  # noqa: E731
    cols = [max(width(r[i]) for r in [headers, *rows]) for i in range(len(headers))]
    line = lambda r: "  ".join(str(c) + " " * (cols[i] - width(c)) for i, c in enumerate(r)).rstrip()  # noqa: E731
    return "\n".join([line(headers), "  ".join("-" * c for c in cols), *map(line, rows)])
