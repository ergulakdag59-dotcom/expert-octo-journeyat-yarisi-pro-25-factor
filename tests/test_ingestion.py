import unittest
from app.ingestion import read_race_csv, parse_turkish_number
from app.scoring import FACTOR_WEIGHTS

class IngestionTests(unittest.TestCase):
    def test_turkish_decimal_comma(self):
        self.assertEqual(parse_turkish_number("12,5"), 12.5)

    def test_turkish_headers_and_grouping(self):
        raw = ("Tarih;Hipodrom;Koşu No;At No;At Adı;Kilo;Jokey;recent_form\\n"
               "23.12.2026;İstanbul;1;3;Örnek At;56,5;Jokey A;80\\n"
               "23.12.2026;İstanbul;1;4;Diğer At;58;Jokey B;70\\n").encode("utf-8")
        parsed = read_race_csv(raw, FACTOR_WEIGHTS)
        self.assertEqual(parsed["race_count"], 1)
        self.assertEqual(parsed["row_count"], 2)
        self.assertEqual(parsed["races"][0]["venue"], "İstanbul")
        self.assertEqual(parsed["races"][0]["horses"][0]["factors"]["recent_form"], 80.0)

    def test_legacy_template_headers_map_to_factor_model(self):
        raw = ("index,horse_name,country,racecourse,race_date,race_number,horse_number,last_six_form,last_three_trend,win_place_rate,class_competition,fitness_rest_days,sire_surface_fit,dam_family_fit,distance_pedigree_fit,surface_distance_aptitude,carried_weight,handicap_rating,draw_position,age_development,jockey_win_rate,horse_jockey_compatibility,trainer_current_form,trainer_course_record,latest_workout,workout_progress,training_consistency,early_speed_pressure,sprint_finish,last_400m_performance,pace_suitability,traffic_positioning\\n"
               "0,EXAMPLE HORSE,TR,İstanbul,2026-12-23,1,1,80,75,60,70,85,70,65,80,75,60,70,80,75,65,70,75,60,80,75,70,85,80,75,80,70\\n").encode("utf-8")
        parsed = read_race_csv(raw, FACTOR_WEIGHTS)
        horse = parsed["races"][0]["horses"][0]
        self.assertEqual(parsed["race_count"], 1)
        self.assertEqual(parsed["races"][0]["venue"], "İstanbul")
        self.assertEqual(horse["factors"]["recent_form"], 80.0)
        self.assertEqual(horse["factors"]["pedigree_origin"], 67.5)
        self.assertEqual(horse["factors"]["sprint_finish"], 77.5)
        self.assertEqual(horse["factors"]["draw_bias_fit"], 80.0)
        self.assertEqual(horse["factors"]["gate_position"], 80.0)

if __name__ == "__main__":
    unittest.main()
