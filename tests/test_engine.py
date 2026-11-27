# -*- coding: UTF-8 -*-
"""专家系统引擎单元测试（零依赖，用 unittest）"""
import sys, os, unittest, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "engine"))
from core import (KnowledgeBase, Rule, Condition, Action, Operator, Fact,
                  InferenceEngine, CFAlgebra, ConflictStrategy, EGG_SECRET)


class TestCFAlgebra(unittest.TestCase):
    def test_combine_positive(self):
        self.assertAlmostEqual(CFAlgebra.combine(0.6, 0.6), 0.84)
    def test_combine_negative(self):
        self.assertAlmostEqual(CFAlgebra.combine(-0.6, -0.6), -0.84)
    def test_combine_opposite(self):
        self.assertAlmostEqual(CFAlgebra.combine(0.8, -0.8), 0.0)
    def test_conjunction(self):
        self.assertEqual(CFAlgebra.conjunction(0.9, 0.5, 0.7), 0.5)
    def test_disjunction(self):
        self.assertEqual(CFAlgebra.disjunction(0.9, 0.5, 0.7), 0.9)


class TestFact(unittest.TestCase):
    def test_matches_eq(self):
        f = Fact("x", 5)
        self.assertTrue(f.matches("x", Operator.EQ, 5))
        self.assertFalse(f.matches("x", Operator.EQ, 6))
    def test_matches_gt(self):
        f = Fact("temp", 35)
        self.assertTrue(f.matches("temp", Operator.GT, 30))
    def test_matches_contains(self):
        f = Fact("msg", "DNS error")
        self.assertTrue(f.matches("msg", Operator.CONTAINS, "DNS"))
    def test_cf_clamp(self):
        self.assertEqual(Fact("x", cf=5).cf, 1.0)
        self.assertEqual(Fact("x", cf=-5).cf, -1.0)


class TestInference(unittest.TestCase):
    def setUp(self):
        self.kb = KnowledgeBase("测试")
        self.kb.add(Rule("R1", "规则1",
            [Condition("a", Operator.EQ, 1)],
            [Action("b", True, 1.0)], cf=0.8))
        self.kb.add(Rule("R2", "规则2",
            [Condition("b", Operator.EQ, True)],
            [Action("c", True, 1.0)], cf=0.9))
    def test_forward_chain(self):
        eng = InferenceEngine(self.kb)
        wm = eng.forward([Fact("a", 1)])
        self.assertIn("b", wm)
        self.assertIn("c", wm)
        self.assertAlmostEqual(wm["c"].cf, 0.72)
    def test_no_duplicate_firing(self):
        eng = InferenceEngine(self.kb)
        wm = eng.forward([Fact("a", 1)])
        fires = [s for s in eng.get_explanation().steps if s.kind == "fire"]
        self.assertEqual(len(fires), 2)  # 每条规则只触发一次
    def test_explanation(self):
        eng = InferenceEngine(self.kb)
        wm = eng.forward([Fact("a", 1)])
        why = eng.get_explanation().why("c")
        self.assertTrue(any("c" in line for line in why))
    def test_reset(self):
        eng = InferenceEngine(self.kb)
        eng.forward([Fact("a", 1)])
        eng.reset()
        self.assertEqual(len(eng.get_explanation().steps), 0)
        self.assertEqual(self.kb.rules[0].fire_count, 0)


class TestKnowledgeBase(unittest.TestCase):
    def test_json_roundtrip(self):
        kb = KnowledgeBase("测试库")
        kb.add(Rule("X1", "示例",
            [Condition("a", Operator.EQ, 1)],
            [Action("b", True)], cf=0.7))
        s = kb.to_json()
        kb2 = KnowledgeBase.from_json(s)
        self.assertEqual(len(kb2), 1)
        self.assertEqual(kb2.rules[0].id, "X1")
        self.assertAlmostEqual(kb2.rules[0].cf, 0.7)
    def test_egg_secret(self):
        kb = KnowledgeBase("x")
        self.assertEqual(kb.to_dict()["egg"], EGG_SECRET)


if __name__ == "__main__":
    unittest.main(verbosity=2)
