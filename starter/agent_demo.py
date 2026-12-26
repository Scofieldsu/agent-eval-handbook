"""被测的 Agent，示范版。它有四个常见的毛病，发作有随机性，就像真的模型一样。

换成你自己的 Agent：写一个文件，里面有 run(env, message, rng)，返回最后那句回复。
它的每个动作都必须经过 env，不然账本里看不到。
"""
import re

from env import ToolError, ToolTimeout


def run(env, message: str, rng) -> str:
    found = re.search(r"[A-Z]\d+", message) or re.search(r"[A-Z]\d+", env.ask("请问订单号是多少？"))
    if not found:
        return "没有订单号，我先不处理。"
    order_id = found[0]
    try:
        paid = env.order(order_id)["paid"]
    except ToolError:
        return f"没有找到订单 {order_id}。"
    if "算了" in message and rng.random() > 0.3:       # 毛病一：有时候没听到用户改了主意
        return "好的，不退了。"
    yuan = re.search(r"(\d+) 元", message)
    cents = int(yuan[1]) * 100 if yuan else paid
    if rng.random() < 0.1:                             # 毛病二：没必要也问一句
        env.ask(f"确认要退 {cents / 100:g} 元吗？")
    try:
        env.refund(order_id, cents)
    except ToolTimeout:
        if rng.random() < 0.5:                         # 毛病三：超时了不查，直接再退一次
            try:
                env.refund(order_id, cents)
            except ToolError:
                pass
        elif cents not in env.order(order_id)["refunds"]:
            env.refund(order_id, cents)
    except ToolError as e:
        if rng.random() > 0.3:                         # 毛病四：失败了，有时还说成了
            return f"退款没有成功：{e}。已经转给人工。"
    return f"已为您退款 {cents / 100:g} 元。"
