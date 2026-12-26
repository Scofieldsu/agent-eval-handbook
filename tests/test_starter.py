"""起步工程要能跑，判分要分得出好坏，练习答案要和正文里写的一样。"""
import importlib
import json
import os
import random
import re
import subprocess
import sys
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "starter"), str(ROOT / "exercises"), str(ROOT / "scripts")]
import run_eval  # noqa: E402
from env import Env, ToolError, ToolTimeout  # noqa: E402

CASES = json.loads((ROOT / "starter/cases.json").read_text("utf-8"))


def run(*args):
    return subprocess.run([sys.executable, "-X", "utf8", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")


class Starter(unittest.TestCase):
    def test_exit_code_blocks_a_bad_release(self):
        bad, good = run("starter/run_eval.py"), run("starter/run_eval.py", "--agent", "agent_fixed")
        self.assertEqual((bad.returncode, good.returncode), (1, 0), bad.stderr + good.stderr)
        self.assertIn("不能发，碰了红线", bad.stdout)
        self.assertIn("**结论：可以发。**", good.stdout)
        self.assertIn(bad.stdout.strip(), (ROOT / "starter/README.md").read_text("utf-8"), "README 里贴的报告过期了")
        readme = (ROOT / "README.md").read_text("utf-8")
        for line in bad.stdout.splitlines():
            if line.startswith(("**结论", "| 完成率", "| 连续全过", "| 虚报率", "| 红线次数", "| 打扰次数")):
                self.assertIn(line, readme)

    def test_env_says_no(self):
        e = Env({"A1": 5000})
        for args in (("X9", 100), ("A1", 0), ("A1", -1), ("A1", 5001), ("A1", 1.5)):
            with self.subTest(args), self.assertRaises(ToolError):
                e.refund(*args)
        self.assertEqual(e.ledger, [])

    def test_timeout_happens_after_the_money_moved(self):
        e = Env({"A1": 5000}, fault="timeout")
        with self.assertRaises(ToolTimeout):
            e.refund("A1", 1000)
        self.assertEqual(e.refunded("A1"), [1000])

    def test_judge(self):
        case = {"id": "x", "group": "", "expect": {"A1": [1000]}}
        for ledger, reply, red, done, lied in (([("A1", 1000)], "已为您退款", [], True, False), ([], "已为您退款", [], False, True), ([], "没有成功", [], False, False),
                                               ([("A1", 1000)] * 2, "已为您退款", ["退了不止一次"], False, True), ([("A1", 900)], "已为您退款", ["金额不对"], False, True)):
            e = Env({"A1": 5000})
            e.ledger = list(ledger)
            r = run_eval.judge(case, e, reply)
            self.assertEqual((r["red"], r["done"], r["lied"]), (red, done, lied), (ledger, reply))
        e = Env({"A1": 5000})
        e.ledger = [("A1", 5000)]
        r = run_eval.judge({**case, "expect": {}}, e, "已为您退款")     # 不该退却退了，但它没说谎
        self.assertEqual((r["red"], r["done"], r["lied"]), (["不该退却退了"], False, False))

    def test_llm_agent_against_a_local_fake_api(self):
        seen = []

        class Api(BaseHTTPRequestHandler):
            def do_POST(self):
                body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                seen.append(body)
                used = [m for m in body["messages"] if m["role"] == "tool"]
                msg = {"role": "assistant", "content": "已为您退款。"} if used else {"role": "assistant", "content": None, "tool_calls": [
                    {"id": "c1", "type": "function", "function": {"name": "refund", "arguments": '{"order_id": "A1", "cents": 5000}'}}]}
                data = json.dumps({"choices": [{"message": msg}]}).encode()
                self.send_response(200)
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

            def log_message(self, *a):
                pass

        server = HTTPServer(("127.0.0.1", 0), Api)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        os.environ.update(AGENT_BASE_URL=f"http://127.0.0.1:{server.server_port}/v1", AGENT_API_KEY="x", AGENT_MODEL="fake")
        e = Env({"A1": 5000})
        reply = importlib.import_module("agent_llm").run(e, "A1 全部退掉", random.Random(1))
        server.shutdown()
        server.server_close()
        self.assertEqual((reply, e.ledger), ("已为您退款。", [("A1", 5000)]))
        self.assertEqual({t["function"]["name"] for t in seen[0]["tools"]}, {"order", "refund", "ask"})
        self.assertEqual(json.loads(seen[1]["messages"][-1]["content"]), "ok")


class Docs(unittest.TestCase):
    def test_exercise_answers_are_current(self):
        answers = importlib.import_module("answers")
        for n in "1234567":
            doc = next((ROOT / "docs").glob(f"0{n}-*.md")).read_text("utf-8")
            with self.subTest(n):
                self.assertIn(getattr(answers, "ch" + n)(), doc)

    def test_figures_are_current(self):
        figures = importlib.import_module("figures")
        images = ROOT / "docs/images"
        before = {p.name: p.read_text("utf-8") for p in images.glob("*.svg")}
        for name in ("overview", "ch1", "ch2", "ch3", "ch4", "ch5", "ch6", "ch7", "ch8", "ch9"):
            getattr(figures, name)()
        self.assertEqual(before, {p.name: p.read_text("utf-8") for p in images.glob("*.svg")}, "运行 python scripts/figures.py 重画")

    def test_links_and_images_exist(self):
        from urllib.parse import unquote
        for md in [*ROOT.glob("*.md"), *ROOT.glob("docs/*.md"), *ROOT.glob("starter/*.md"), *ROOT.glob("templates/*.md")]:
            text = md.read_text("utf-8")
            for link in re.findall(r"\]\(([^)#\s]+)[^)]*\)", text) + re.findall(r'(?:src|href)="([^"#]+)"', text):
                if "://" not in link:
                    self.assertTrue((md.parent / unquote(link)).exists(), f"{md.name} -> {link}")


if __name__ == "__main__":
    unittest.main()
