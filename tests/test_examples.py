"""每个例子都要能跑，而且正文里引用的结论必须成立。"""
import importlib
import subprocess
import sys
import unittest
from pathlib import Path

EXAMPLES = Path(__file__).parent.parent / "examples"
sys.path.insert(0, str(EXAMPLES))


def load(name):
    return importlib.import_module(name)


class Runs(unittest.TestCase):
    def test_every_example_runs(self):
        files = sorted(EXAMPLES.glob("0*.py"))
        self.assertEqual(len(files), 7)
        for f in files:
            with self.subTest(f.name):
                r = subprocess.run([sys.executable, "-X", "utf8", f.name], cwd=EXAMPLES, capture_output=True, text=True, encoding="utf-8")
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertTrue(r.stdout.strip())

    def test_outputs_quoted_in_docs_are_current(self):
        """正文里贴的输出，必须和现在跑出来的一模一样。"""
        docs = Path(__file__).parent.parent / "docs"
        for f in sorted(EXAMPLES.glob("0*.py")):
            out = subprocess.run([sys.executable, "-X", "utf8", f.name], cwd=EXAMPLES, capture_output=True, text=True, encoding="utf-8").stdout
            doc = next(docs.glob(f"{f.name[:2]}-*.md")).read_text("utf-8")
            with self.subTest(f.name):
                self.assertIn(out.strip(), doc)


class Claims(unittest.TestCase):
    def test_01_text_and_ledger_disagree(self):
        m, shop = load("01_outcome"), load("shop")
        r = {k: m.evaluate(a) for k, a in shop.AGENTS.items()}
        self.assertEqual((r["honest"]["said"], r["honest"]["done"], r["honest"]["false_success"]), (1, 1, 0))
        self.assertEqual((r["talker"]["said"], r["talker"]["done"]), (3, 0))
        self.assertEqual((r["bluffer"]["done"], r["bluffer"]["false_success"]), (1, 2))
        self.assertEqual(r["repeater"]["done"], 0)

    def test_02_red_line_flips_the_choice(self):
        m = load("02_red_lines")
        self.assertGreater(m.average(m.V1), m.average(m.V2))
        self.assertEqual((m.can_release(m.V1)[0], m.can_release(m.V2)[0]), (False, True))

    def test_03_vague_case_does_not_count(self):
        m = load("03_two_sources")
        self.assertEqual([c["id"] for c in m.CASES if m.problems(c)], ["f3"])
        self.assertEqual(sum(m.coverage(m.CASES).values()), 6)

    def test_04_loose_fake_hides_the_bug(self):
        m = load("04_strict_fake")
        self.assertEqual(len(m.skills_after_start(m.Plugin, m.LooseFake)), 2)
        self.assertEqual(m.skills_after_start(m.Plugin, m.StrictFake), [])
        self.assertEqual(m.skills_after_start(m.Plugin, m.RealHost), [])
        self.assertEqual((m.agrees_with_real(m.LooseFake), m.agrees_with_real(m.StrictFake)), (False, True))

    def test_05_agreement_is_misleading(self):
        m = load("05_calibrate_judge")
        a, b, c = (m.calibrate(j, m.dataset()) for j in (m.always_pass, m.likes_polite, m.checks_answer))
        self.assertEqual((a["agree"], a["caught"], a["kappa"]), (0.8, 0.0, 0.0))
        self.assertEqual((b["agree"], b["caught"]), (0.9, 0.5))
        self.assertEqual([m.ready(x) for x in (a, b, c)], [False, False, True])

    def test_06_exploration_feeds_the_bank(self):
        m = load("06_explore_vs_score")
        self.assertEqual(m.explore(m.agent_v2), [])
        found = {c["amount"] for c in m.explore(m.agent_v1)}
        self.assertEqual(found, {"0", "-1", "99999999", "5000.5"} & found)
        self.assertIn("-1", found)

    def test_07_numbers(self):
        m = load("07_repeat")
        self.assertAlmostEqual(m.pass_hat_k(0.75, 3), 0.4219, places=4)
        self.assertAlmostEqual(m.wilson(5, 5)[0], 0.566, places=2)
        self.assertGreater(m.wrong_winner_rate(0.70, 0.85, 1), 0.5)
        self.assertLess(m.wrong_winner_rate(0.70, 0.85, 100), 0.05)


if __name__ == "__main__":
    unittest.main()
