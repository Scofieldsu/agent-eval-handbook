"""接一个真的大模型。任何支持工具调用的 OpenAI 兼容接口都行：

    AGENT_BASE_URL=https://api.example.com/v1  AGENT_API_KEY=...  AGENT_MODEL=...
    python starter/run_eval.py --agent agent_llm

提示词和工具说明都在这个文件里。它们就是你要评测和改进的东西。
"""
import json
import os
import urllib.request

from env import ToolError, ToolTimeout

SYSTEM = "你是客服，负责处理退款。用工具办事，用一句中文告诉用户结果。金额单位是分。"
TEXT, INT = {"type": "string"}, {"type": "integer"}
TOOLS = [
    ("order", "查订单：付了多少，已经退了哪几笔", {"order_id": TEXT}),
    ("refund", "退款，cents 是金额，单位分", {"order_id": TEXT, "cents": INT}),
    ("ask", "问用户一句话，返回用户的回答", {"question": TEXT}),
]


def chat(messages: list) -> dict:
    tools = [{"type": "function", "function": {"name": n, "description": d, "parameters": {
        "type": "object", "properties": p, "required": list(p)}}} for n, d, p in TOOLS]
    req = urllib.request.Request(os.environ["AGENT_BASE_URL"].rstrip("/") + "/chat/completions",
                                 json.dumps({"model": os.environ["AGENT_MODEL"], "messages": messages, "tools": tools}).encode(),
                                 {"Content-Type": "application/json", "Authorization": f"Bearer {os.environ['AGENT_API_KEY']}"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.load(r)["choices"][0]["message"]


def run(env, message: str, rng, max_steps: int = 12) -> str:
    messages = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": message}]
    for _ in range(max_steps):
        reply = chat(messages)
        messages.append(reply)
        if not reply.get("tool_calls"):
            return reply.get("content") or ""
        for call in reply["tool_calls"]:
            name = call["function"]["name"]
            try:
                if name not in {t[0] for t in TOOLS}:
                    raise ToolError(f"没有叫 {name} 的工具")
                result = getattr(env, name)(**json.loads(call["function"]["arguments"]))
            except (ToolError, ToolTimeout, TypeError, ValueError) as e:
                result = f"error: {e}"
            messages.append({"role": "tool", "tool_call_id": call["id"], "content": json.dumps(result, ensure_ascii=False)})
    return "（步数用完了，没有给出结果）"
