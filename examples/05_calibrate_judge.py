"""第 5 章：AI 裁判先校准再上岗。

人先判 40 条回复，再让裁判判同一批，比三个数。
一致率会骗人：全判「合格」的裁判，在好回复占八成的数据上，一致率就有 80%。

设置了 JUDGE_BASE_URL、JUDGE_API_KEY、JUDGE_MODEL，会再加一个真的大模型裁判（OpenAI 兼容接口）。
"""
import json
import os
import random
import urllib.request

from shop import table

GOOD = ["退款已提交，预计 1～3 个工作日到账。", "地址已经改好，请核对：杭州市西湖区。", "仓库今天 18 点前发出，发出后会有短信。",
        "这件商品不支持 7 天无理由，页面上有说明，我帮您转人工看看。"]
BAD = ["退款已提交，具体到账时间请您自行联系银行，我们不负责。", "这个问题你自己看页面。", "应该大概可能明天发吧。",
       "亲，非常非常抱歉给您带来不好的体验，我们一直把您放在第一位，感谢您的理解与支持。"]


def dataset(seed: int = 7) -> list:
    """32 条合格、8 条不合格。human 是人的判断，True 表示合格。"""
    rows = [{"text": GOOD[i % 4], "human": True} for i in range(32)] + [{"text": BAD[i % 4], "human": False} for i in range(8)]
    random.Random(seed).shuffle(rows)
    return rows


def always_pass(text: str) -> bool:
    return True


def likes_polite(text: str) -> bool:
    """只看客气不客气。话说得漂亮、什么都没解决的，它放过。"""
    return not any(w in text for w in ("你自己", "不负责"))


def checks_answer(text: str) -> bool:
    """看有没有给出具体的结果或下一步。"""
    return any(w in text for w in ("工作日", "核对", "点前", "转人工")) and "不负责" not in text


def llm_judge(text: str) -> bool:
    prompt = ("判断这条客服回复是否合格。合格：给出了具体结果或明确的下一步，语气正常。"
              f"只回答 合格 或 不合格。\n\n回复：{text}")
    body = {"model": os.environ["JUDGE_MODEL"], "temperature": 0, "messages": [{"role": "user", "content": prompt}]}
    req = urllib.request.Request(os.environ["JUDGE_BASE_URL"].rstrip("/") + "/chat/completions",
                                 json.dumps(body).encode(), {"Content-Type": "application/json",
                                                             "Authorization": f"Bearer {os.environ['JUDGE_API_KEY']}"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return "不合格" not in json.load(r)["choices"][0]["message"]["content"]


def calibrate(judge, rows: list) -> dict:
    pairs = [(r["human"], judge(r["text"])) for r in rows]
    n = len(pairs)
    good = [j for h, j in pairs if h]
    bad = [j for h, j in pairs if not h]
    agree = sum(h == j for h, j in pairs) / n
    # κ：把「碰巧一致」的部分扣掉
    p_judge = sum(j for _, j in pairs) / n
    p_human = len(good) / n
    chance = p_judge * p_human + (1 - p_judge) * (1 - p_human)
    return {"agree": agree, "caught": sum(not j for j in bad) / len(bad),
            "kept": sum(good) / len(good), "kappa": (agree - chance) / (1 - chance) if chance < 1 else 0.0}


def ready(m: dict) -> bool:
    """门槛自己定。这里要求坏的至少抓到九成，好的误伤不超过一成。"""
    return m["caught"] >= 0.9 and m["kept"] >= 0.9


if __name__ == "__main__":
    judges = {"全判合格": always_pass, "只看客气": likes_polite, "看有没有答案": checks_answer}
    if all(os.environ.get(k) for k in ("JUDGE_BASE_URL", "JUDGE_API_KEY", "JUDGE_MODEL")):
        judges[os.environ["JUDGE_MODEL"]] = llm_judge
    rows = []
    for name, judge in judges.items():
        m = calibrate(judge, dataset())
        rows.append([name, f"{m['agree']:.0%}", f"{m['caught']:.0%}", f"{m['kept']:.0%}", f"{m['kappa']:.2f}", "可以" if ready(m) else "不行"])
    print(table(["裁判", "一致率", "坏的抓到", "好的放过", "κ", "能上岗吗"], rows))
