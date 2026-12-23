import unittest
from app.scoring import FACTOR_WEIGHTS, score_horse, rank_horses, analyze_hidden_favorite
from app.main import Horse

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

    def test_ranking_includes_historical_agf_when_supplied(self):
        ranked = rank_horses([{
            "name": "Sürpriz", "factors": {},
            "agf_history": [{"agf_rank": 4, "agf_percent": 3.5, "finish_position": 1}],
        }])
        self.assertEqual(ranked[0]["historical_agf"]["low_agf_wins_le_5_percent"], 1)
        self.assertEqual(ranked[0]["historical_agf"]["signal"], "dusuk_agf_ile_kazanmis")

    def test_rank_api_model_accepts_agf_history(self):
        horse = Horse(name="Sürpriz", agf_history=[
            {"agf_rank": 5, "agf_percent": 4.0, "finish_position": 1}
        ])
        ranked = rank_horses([horse.model_dump()])
        self.assertEqual(ranked[0]["historical_agf"]["low_agf_wins_le_5_percent"], 1)

    def test_hidden_favorite_radar_requires_real_signals_and_does_not_change_base_score(self):
        self.assertEqual(analyze_hidden_favorite({})["status"], "veri_yok")
        horse = {"name": "Radar", "factors": {},
                 "hidden_favorite_signals": {"recent_finishes": [2, 3, 4], "workout_score": 82}}
        ranked = rank_horses([horse])[0]
        self.assertEqual(ranked["score"], 50.0)
        self.assertEqual(ranked["hidden_favorite_radar"]["status"], "guclu_sinyal")
        self.assertEqual(ranked["hidden_favorite_radar"]["signal_count"], 2)

    def test_hidden_favorite_radar_ignores_invalid_values(self):
        result = analyze_hidden_favorite({"workout_score": "bilinmiyor", "recent_finishes": ["x", 0]})
        self.assertEqual(result["status"], "veri_yok")

    def test_rank_api_model_accepts_hidden_favorite_signals(self):
        horse = Horse(name="Radar", hidden_favorite_signals={"workout_score": 80, "jockey_form_score": 75})
        ranked = rank_horses([horse.model_dump()])
        self.assertEqual(ranked[0]["hidden_favorite_radar"]["status"], "guclu_sinyal")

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
