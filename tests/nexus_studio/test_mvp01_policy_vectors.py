"""RB06 portable candidates exercise the production pure RM09 policy."""
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "prototype/runemotion-m01"))
from engine import resolve_mvp_effect, resolve_mvp_policy


class MVP01PolicyVectors(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.vectors = json.loads((ROOT / "tests/fixtures/rm09_mvp01_portable_vectors.json").read_text())

    def test_selection_vectors_call_pure_rm09_policy(self):
        base = self.vectors["input"]
        for case in self.vectors["cases"]:
            with self.subTest(case=case["id"]):
                facts = json.loads(json.dumps(base))
                facts.update(case.get("patch", {}))
                result = resolve_mvp_policy(case["intervention"], facts)
                expected = case["expected"]
                for key, value in expected.items():
                    if key == "rejected":
                        self.assertEqual(result.get("rejected", False), value)
                    elif key == "action":
                        self.assertEqual(result.get("action"), value)
                    elif key == "scores":
                        self.assertEqual(result.get("scores"), value)
                    else:
                        self.assertEqual(result.get(key), value)

    def test_g01_effect_vectors_call_same_pure_rm09_policy(self):
        for case in self.vectors["effect_cases"]:
            with self.subTest(case=case["id"]):
                result = resolve_mvp_effect(case["intervention"], case["input"])
                for key, value in case["expected"].items():
                    if key == "rejected":
                        self.assertEqual(result.get("rejected", False), value)
                    else:
                        self.assertEqual(result.get(key), value)


if __name__ == "__main__":
    unittest.main()
