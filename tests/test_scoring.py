import unittest
from app.scoring import FACTOR_WEIGHTS, score_horse, rank_horses

class ScoringTests(unittest.TestCase):
    def test_weights_total_100_and_count_25(self):
        self.assertEqual(len(FACTOR_WEIGHTS), 25)
        self.assertEqual(sum(FACTOR_WEIGHTS.values()), 100)

    def test_missing_inputs_are_neutral_and_reduce_confidence(self):
        result = score_horse({})
        self.assertEqual(result["score"], 50.0)
        self.assertEqual(result["confidence"], 0.0)
        self.assertEqual(len(result["missing_factors"]), 25)

    def test_full_score_and_clamping(self):
        factors = {name: 100 for name in FACTOR_WEIGHTS}
        factors["recent_form"] = 140
        result = score_horse(factors)
        self.assertEqual(result["score"], 100.0)
        self.assertEqual(result["confidence"], 100.0)
        self.assertEqual(result["breakdown"]["recent_form"]["score"], 100.0)

    def test_ranking_is_descending(self):
        horses = [
            {"name": "A", "factors": {"recent_form": 10}},
            {"name": "B", "factors": {"recent_form": 90}},
        ]
        ranked = rank_horses(horses)
        self.assertEqual([h["name"] for h in ranked], ["B", "A"])
        self.assertEqual([h["rank"] for h in ranked], [1, 2])

if __name__ == "__main__":
    unittest.main()
