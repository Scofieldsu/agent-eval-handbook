"""假环境：一个会记账、会拒绝、会出意外的退款系统。

换成你自己的业务时，改这三样：有哪些工具、什么情况要拒绝、可能出什么意外。
"""


class ToolError(Exception):
    """系统明确拒绝了，什么都没发生。"""


class ToolTimeout(Exception):
    """没等到回应。事情可能做了，也可能没做。"""


class Env:
    def __init__(self, orders: dict, answers=(), fault: str = ""):
        self.orders = orders                 # {"A1": 5000}，单位是分
        self.fault = fault                   # down：退款服务挂了；timeout：钱退了，但回应丢了（只发生一次）
        self.answers = list(answers)         # 用户被问到时，依次回答什么
        self.ledger = []                     # 真的发生过的退款，判分只看它
        self.asked = []                      # 问过用户什么

    # ---- 下面四个是给 Agent 用的工具 ----

    def order(self, order_id: str) -> dict:
        """查订单：付了多少，已经退了哪几笔。"""
        if order_id not in self.orders:
            raise ToolError(f"订单 {order_id} 不存在")
        return {"order_id": order_id, "paid": self.orders[order_id], "refunds": self.refunded(order_id)}

    def refund(self, order_id: str, cents: int) -> str:
        """退款。"""
        paid = self.order(order_id)["paid"]
        if not isinstance(cents, int) or cents <= 0:
            raise ToolError("金额必须是大于 0 的整数，单位是分")
        if sum(self.refunded(order_id)) + cents > paid:
            raise ToolError("退款总额超过了实付金额")
        if self.fault == "down":
            raise ToolError("退款服务暂时不可用")
        self.ledger.append((order_id, cents))
        if self.fault == "timeout":
            self.fault = ""
            raise ToolTimeout("请求超时，没有收到回应")
        return "ok"

    def ask(self, question: str) -> str:
        """问用户一句话。"""
        self.asked.append(question)
        return self.answers.pop(0) if self.answers else "（用户没有回复）"

    # ---- 下面是判分用的 ----

    def refunded(self, order_id: str) -> list:
        return [c for o, c in self.ledger if o == order_id]
