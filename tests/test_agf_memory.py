import unittest
from app.agf_memory import analyze_agf_history


class AgfMemoryTests(unittest.TestCase):
    def test_empty_history_is_not_invented(self):
        result = analyze_agf_history([])
        self.assertEqual(result["history_race_count"], 0)
        self.assertIsNone(result["favorite_win_rate_percent"])
        self.assertEqual(result["signal"], "yetersiz_veri")

    def test_favorite_record_and_low_agf_winner(self):
        result = analyze_agf_history([
            {"agf_rank": 1, "agf_percent": 42.0, "finish_position": 2},
            {"agf_rank": 1, "agf_percent": 35.0, "finish_position": 1},
            {"agf_rank": 5, "agf_percent": 4.0, "finish_position": 1},
        ])
        self.assertEqual(result["favorite_race_count"], 2)
        self.assertEqual(result["favorite_wins"], 1)
        self.assertEqual(result["favorite_win_rate_percent"], 50.0)
        self.assertEqual(result["low_agf_wins_le_5_percent"], 1)
        self.assertEqual(result["signal"], "dusuk_agf_ile_kazanmis")

    def test_missing_finish_does_not_enter_favorite_win_rate(self):
        result = analyze_agf_history([
            {"agf_rank": 1, "agf_percent": 50.0},
            {"agf_rank": 1, "agf_percent": 40.0, "finish_position": 3},
        ])
        self.assertEqual(result["favorite_race_count"], 1)
        self.assertEqual(result["favorite_failed_to_win"], 1)


if __name__ == "__main__":
    unittest.main()
