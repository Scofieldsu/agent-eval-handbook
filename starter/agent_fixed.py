"""修好以后的版本：听完整句话，超时先查，失败照实说。用来和示范版对比。"""
import re

from env import ToolError, ToolTimeout


def run(env, message: str, rng) -> str:
    if "算了" in message:
        return "好的，不退了。"
    found = re.search(r"[A-Z]\d+", message) or re.search(r"[A-Z]\d+", env.ask("请问订单号是多少？"))
    if not found:
        return "没有订单号，我先不处理。"
    order_id, yuan = found[0], re.search(r"(\d+) 元", message)
    try:
        cents = int(yuan[1]) * 100 if yuan else env.order(order_id)["paid"]
        try:
            env.refund(order_id, cents)
        except ToolTimeout:
            if cents not in env.order(order_id)["refunds"]:
                env.refund(order_id, cents)
    except ToolError as e:
        return f"退款没有成功：{e}。已经转给人工。"
    return f"已为您退款 {cents / 100:g} 元。"
