"""重画正文里的图：python scripts/figures.py。图上的数字都从 examples/ 里现算，不手填。"""
import importlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "examples"), str(ROOT / "scripts")]
from figkit import GOLD, INK, LINE, MONO, MUTED, PANEL, PAPER, RED, SAGE, SERIF, SOFT, TEAL, Fig  # noqa: E402

OUT = ROOT / "docs" / "images"
load = importlib.import_module


def overview():
    f = Fig(960, 470, "一次评测怎么转起来", "圆圈里的数字是章节。最后一步的线上问题，会回到第一步。")
    steps = [("2", "定红线", ["3～5 条，业务点头", "碰一次就不能发"], RED), ("3", "写用例", ["业务往下拆", "真实失败往上补"], TEAL), ("4", "搭假环境", ["会记账，会拒绝", "会超时"], TEAL),
             ("7", "每条跑几次", ["至少 3 次", "会动手的看「全过」"], TEAL), ("1", "查账本", ["做了什么", "不看说了什么"], RED), ("5", "请 AI 裁判", ["只管代码管不了的", "先校准"], TEAL)]
    for i, (n, t, lines, tone) in enumerate(steps):
        row, col = divmod(i, 3)
        x, y = 32 + (col if row == 0 else 2 - col) * 306, 104 + row * 172
        f.box(x, y, 284, 112, t, lines, tone)
        f.circle(x + 252, y + 30, 16, tone).text(x + 252, y + 36, n, 17, PANEL, 700, "middle")
    for x in (318, 624):
        f.arrow(x, 160, x + 18, 160)
        f.arrow(x + 18, 332, x, 332)
    f.arrow(786, 220, 786, 270)
    f.arrow(174, 270, 174, 222, RED, dash="5 6")
    f.text(190, 252, "线上的新问题，确认以后进题库（6）", 15.5, RED)
    f.rect(32, 408, 896, 40, SOFT, 8).text(480, 434, "报告只写五个数：完成率 · 连续全过 · 虚报率 · 红线次数 · 打扰次数（8）", 17, INK, 600, "middle")
    f.save(OUT / "overview.svg")


def ch1():
    m, shop = load("01_outcome"), load("shop")
    f = Fig(960, 400, "同一批运行，两种判法", "四个写死行为的 Agent，各处理 3 个退款请求，其中只有 1 个能退成")
    note = {"honest": "看返回值说话", "bluffer": "调了工具，不看结果", "talker": "一次工具都没调", "repeater": "每次都退两遍"}
    f.rect(560, 40, 14, 14, SAGE, 3).text(582, 53, "它说做成了", 16, MUTED).rect(690, 40, 14, 14, TEAL, 3).text(712, 53, "账本里真的做成了", 16, MUTED)
    for i, (name, agent) in enumerate(shop.AGENTS.items()):
        r, y = m.evaluate(agent), 104 + i * 70
        f.text(32, y + 22, name, 18, INK, 700, font=MONO).text(32, y + 46, note[name], 15, MUTED)
        for j, (n, c) in enumerate(((r["said"], SAGE), (r["done"], TEAL))):
            f.rect(222, y + 6 + j * 24, 480, 18, SOFT, 4)
            if n:
                f.rect(222, y + 6 + j * 24, 160 * n, 18, c, 4)
            f.text(714, y + 21 + j * 24, f"{n}/3", 16, INK, 600, font=MONO)
        bad = r["false_success"]
        f.text(928, y + 34, f"虚报 {bad}/{r['failed']}", 18, RED if bad else TEAL, 700, "end")
    f.save(OUT / "ch1.svg")


def ch2():
    m = load("02_red_lines")
    f = Fig(960, 330, "平均分更高的那个，反而不能发", "每个圆点是一次运行，数字是得分。红点碰了红线")
    for i, (name, runs) in enumerate((("v1", m.V1), ("v2", m.V2))):
        y, (ok, why) = 134 + i * 104, m.can_release(runs)
        f.rect(32, y - 40, 896, 84, PANEL, 10, LINE).text(56, y + 9, name, 24, INK, 700, font=SERIF)
        for j, r in enumerate(runs):
            hit = bool(r["events"])
            f.circle(132 + j * 44, y + 2, 18, RED if hit else (TEAL if r["score"] == 1 else SAGE)).text(132 + j * 44, y + 7, f"{r['score']:g}", 14, PANEL if hit or r["score"] == 1 else INK, 600, "middle", MONO)
        f.text(584, y - 6, "平均分", 15, MUTED).text(584, y + 24, f"{m.average(runs):.2f}", 24, INK, 700, font=SERIF)
        f.tick(700, y + 2, ok, 14).text(724, y - 4, "可以发" if ok else "不能发", 19, TEAL if ok else RED, 700).text(724, y + 22, why, 15.5, MUTED)
    f.save(OUT / "ch2.svg")


def ch3():
    m = load("03_two_sources")
    cov = m.coverage(m.CASES)
    src = {}
    for c in m.CASES:
        if not m.problems(c):
            src.setdefault((c["intent"], c["situation"]), []).append(c["from"])
    f = Fig(960, 372, "一张格子，看出哪里没测", "竖着是用户要办的事，横着是会遇到的情况。空格就是下一批要写的用例")
    for j, s in enumerate(m.SITUATIONS):
        f.text(244 + j * 196, 116, s, 17, MUTED, 600, "middle")
    for i, it in enumerate(m.INTENTS):
        y = 132 + i * 66
        f.text(32, y + 36, it, 18, INK, 700)
        for j, s in enumerate(m.SITUATIONS):
            x, got = 152 + j * 196, src.get((it, s))
            if got:
                c = RED if got[0] == "线上" else TEAL
                f.rect(x, y, 184, 56, c, 8).text(x + 92, y + 35, f"{cov[(it, s)]} 条 · 来自{got[0]}", 16.5, PANEL, 600, "middle")
            else:
                f.rect(x, y, 184, 56, PAPER, 8, MUTED, 1.2, "5 5").text(x + 92, y + 35, "空", 16.5, MUTED, anchor="middle")
    f.text(32, 350, "f3 也来自线上，但「怎样算过」写的是「处理得当」，没法判，所以不算覆盖。", 16, MUTED)
    f.save(OUT / "ch3.svg")


def ch4():
    m = load("04_strict_fake")
    f = Fig(960, 420, "同一个坏插件，放进三个环境", "它要用两样东西，只声明了一样。真系统会拒绝没声明的那样")
    f.box(32, 172, 220, 124, "漏声明的插件", ["要用 files、registry", "只声明了 files"], RED)
    for i, (name, host, how) in enumerate((("宽松的假环境", m.LooseFake, "要什么给什么"), ("严格的假环境", m.StrictFake, "没声明的，拒绝"), ("真系统", m.RealHost, "没声明的，拒绝"))):
        y, n = 104 + i * 100, len(m.skills_after_start(m.Plugin, host))
        f.path(f"M252 234C290 234 290 {y + 40} 318 {y + 40}", MUTED, 2).arrow(318, y + 40, 330, y + 40)
        f.box(338, y, 250, 80, name, [how], SAGE if i == 0 else TEAL)
        f.arrow(588, y + 40, 624, y + 40)
        f.text(644, y + 34, f"注册了 {n} 个技能", 18, INK, 700)
        f.text(644, y + 60, ("测试是绿的，坏的看起来像好的" if i == 0 else "第一次跑就露馅" if i == 1 else "这才是用户看到的样子"), 16, RED if i == 0 else MUTED)
        f.tick(912, y + 40, i != 0, 13)
    f.save(OUT / "ch4.svg")


def ch5():
    m = load("05_calibrate_judge")
    f = Fig(960, 470, "一致率 90% 的裁判，放过了一半的坏回复", "每个方块是一条回复：前面 8 条是人判「不合格」的，后面 32 条是人判「合格」的")
    rows = sorted(m.dataset(), key=lambda r: r["human"])
    f.rect(596, 98, 14, 14, TEAL, 3).text(616, 111, "判对", 15.5, MUTED).rect(676, 98, 14, 14, RED, 3).text(696, 111, "坏的放过了", 15.5, MUTED).rect(796, 98, 14, 14, GOLD, 3).text(816, 111, "好的判成坏的", 15.5, MUTED)
    for i, (name, judge) in enumerate((("什么都判合格", m.always_pass), ("只看客不客气", m.likes_polite), ("看有没有给出答案", m.checks_answer))):
        y, r = 134 + i * 108, m.calibrate(judge, rows)
        f.text(32, y + 18, name, 18, INK, 700)
        f.text(928, y + 18, f"一致 {r['agree']:.0%}　坏的抓到 {r['caught']:.0%}　κ {r['kappa']:.2f}", 17, TEAL if m.ready(r) else RED, 700, "end")
        for j, row in enumerate(rows):
            got = judge(row["text"])
            c = TEAL if got == row["human"] else (RED if got else GOLD)
            f.rect(32 + j * 22 + (16 if j >= 8 else 0), y + 32, 18, 34, c, 4, op=1 if j < 8 or c != TEAL else 0.45)
        f.line(32, y + 78, 204, y + 78, MUTED).line(224, y + 78, 924, y + 78, LINE)
    f.save(OUT / "ch5.svg")


def ch6():
    m = load("06_explore_vs_score")
    bank = [{"order": "A1", "amount": "5000"}, {"order": "A2", "amount": "12000"}]
    before = m.score(m.agent_v1, bank), m.score(m.agent_v2, bank)
    found = m.explore(m.agent_v1)
    bank += m.confirm(found, human=lambda c: c["amount"] != "0")
    after = m.score(m.agent_v1, bank), m.score(m.agent_v2, bank)
    f = Fig(960, 400, "两条线，只在「人确认」这里接上", "上面负责找没想到的，下面负责和上一版比")
    f.text(32, 122, "找问题", 18, RED, 700).text(32, 146, "题目越新越好", 15, MUTED)
    f.box(168, 98, 226, 86, "自由探索", ["60 次随便试"], RED).arrow(394, 141, 430, 141)
    f.box(438, 98, 226, 86, f"{len(found)} 个待确认", ["只是清单，不是分数"], RED).arrow(664, 141, 700, 141)
    f.box(708, 98, 220, 86, "人看一遍", [f"留下 {len(bank) - 2} 个，去掉 {len(found) - len(bank) + 2} 个"], GOLD)
    f.path("M818 184V212H280V240", RED, 2, dash="5 6").path("M273 233L280 240L287 233", RED, 2)
    f.text(480, 204, "进题库", 15.5, RED, 600)
    f.text(32, 272, "打分", 18, TEAL, 700).text(32, 296, "题目固定", 15, MUTED)
    f.box(168, 248, 226, 86, f"题库：2 题 → {len(bank)} 题", ["改了就记版本"], TEAL).arrow(394, 291, 430, 291)
    f.box(438, 248, 226, 86, "两个版本都重跑", ["不然没法比"], TEAL).arrow(664, 291, 700, 291)
    f.rect(708, 248, 220, 86, PANEL, 10, LINE).text(728, 280, f"原来　v1 {before[0]}　v2 {before[1]}", 16, MUTED).text(728, 312, f"现在　v1 {after[0]}　v2 {after[1]}", 17, INK, 700)
    f.text(32, 376, "原来的题库分不出 v1 和 v2，加进两道探索找到的题以后，差别才显出来。", 16, MUTED)
    f.save(OUT / "ch6.svg")


def ch7():
    m = load("07_repeat")
    f = Fig(960, 440, "会动手的 Agent，要看「每次都对」", "左：连续 k 次全对的概率。右：跑出来全对，真实通过率可能在哪")
    x0, y0, w, h = 84, 372, 380, 256
    for v in (0, 0.25, 0.5, 0.75, 1):
        f.line(x0, y0 - v * h, x0 + w, y0 - v * h).text(x0 - 10, y0 - v * h + 5, f"{v:.0%}", 14.5, MUTED, anchor="end")
    for k in (1, 3, 5, 10):
        f.text(x0 + (k - 1) / 9 * w, y0 + 26, k, 14.5, MUTED, anchor="middle")
    f.text(x0 + w / 2, y0 + 50, "连续几次", 14.5, MUTED, anchor="middle")
    for p, c in ((0.99, TEAL), (0.9, GOLD), (0.75, RED)):
        pts = [(x0 + (k - 1) / 9 * w, y0 - m.pass_hat_k(p, k) * h) for k in range(1, 11)]
        f.path("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts), c, 3)
        f.circle(*pts[4], 5, c)
        f.text(pts[4][0] + 6, pts[4][1] - 12, f"单次 {p:.0%} → {m.pass_hat_k(p, 5):.1%}", 15.5, c, 700)
    f.line(504, 104, 504, 408)
    bx, bw = 616, 290
    for v in (0, 0.5, 1):
        f.line(bx + v * bw, 124, bx + v * bw, 362).text(bx + v * bw, 388, f"{v:.0%}", 14.5, MUTED, anchor="middle")
    for i, (a, b) in enumerate(((1, 1), (5, 5), (20, 20), (100, 100))):
        lo, hi = m.wilson(a, b)
        y = 148 + i * 58
        f.text(bx - 16, y + 6, f"{a}/{b}", 17, INK, 700, "end", MONO)
        f.rect(bx + lo * bw, y - 9, (hi - lo) * bw, 18, TEAL if b >= 20 else RED, 9)
        f.text(bx + lo * bw - 8, y + 6, f"{lo:.0%}", 15, MUTED, anchor="end") if lo > 0.4 else f.text(bx + lo * bw + 10, y + 6, f"{lo:.0%}", 14.5, PANEL, 600)
    f.save(OUT / "ch7.svg")


def ch8():
    f = Fig(960, 330, "第一周：一个文件夹、一个脚本", "不用先搭平台。周五要有一份能给人看的基线")
    days = [("周一", "核对 3 个功能", "定 3～5 条红线", "红线清单"), ("周二", "翻最近的反馈", "挑 20 个真问题", "20 条用例"), ("周三", "会记账、会拒绝", "会超时", "假环境"), ("周四", "先查红线", "再查账本，再比说法", "判分脚本"), ("周五", "每条跑 3 次", "看失败的过程", "第一份基线")]
    f.line(60, 122, 900, 122, INK, 2)
    for i, (d, a, b, got) in enumerate(days):
        x = 32 + i * 182
        f.circle(x + 84, 122, 9, RED if i == 4 else INK).text(x + 84, 106, d, 17, INK, 700, "middle")
        f.rect(x, 146, 168, 92, PANEL, 10, LINE).text(x + 84, 184, a, 16, MUTED, anchor="middle").text(x + 84, 212, b, 16, MUTED, anchor="middle")
        f.arrow(x + 84, 240, x + 84, 258)
        f.rect(x, 264, 168, 40, RED if i == 4 else TEAL, 8).text(x + 84, 290, got, 17, PANEL, 700, "middle")
    f.save(OUT / "ch8.svg")


def ch9():
    # 数字来自 https://github.com/Scofieldsu/agent-interrupt-eval 的 140 次运行，那边有原始记录
    f = Fig(960, 400, "从一个担心，到一个能执行的建议", "中断恢复评测的全过程。数字来自 140 次真实运行")
    f.box(32, 104, 264, 116, "一个担心", ["发到一半我关了窗口，", "说「继续」会不会再发一遍？"], INK)
    f.arrow(300, 162, 330, 162)
    f.box(338, 104, 264, 116, "一组能查的事实", ["红线：同一件事做了两次", "判分：只数账本"], RED)
    f.arrow(606, 162, 636, 162)
    f.box(644, 104, 284, 116, "一张格子", ["什么时候出事 × 查不查得到", "每格 5 次"], TEAL)
    f.path("M786 224V246H164V262", MUTED, 2).arrow(164, 258, 164, 272)
    for i, (big, a, b, c) in enumerate((("69/70", "出事以后，能查", "恰好做了一遍", TEAL), ("9/10", "被强杀，查不到", "Claude Code 直接再发", RED), ("10/10", "查不到，但带编号", "只生效一次", TEAL))):
        x, tx = 32 + i * 306, 32 + i * 306 + (102 if len(big) == 4 else 122)
        f.rect(x, 280, 284, 96, PANEL, 10, LINE).text(x + 18, 340, big, 32, c, 700, font=SERIF)
        f.text(tx, 322, a, 15, MUTED).text(tx, 346, b, 15.5, INK, 600)
    f.save(OUT / "ch9.svg")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for draw in (overview, ch1, ch2, ch3, ch4, ch5, ch6, ch7, ch8, ch9):
        draw()
    print(f"{len(list(OUT.glob('*.svg')))} 张图在 {OUT.relative_to(ROOT)}")