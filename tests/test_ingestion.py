import unittest
from app.ingestion import read_race_csv, parse_turkish_number
from app.scoring import FACTOR_WEIGHTS

class IngestionTests(unittest.TestCase):
    def test_turkish_decimal_comma(self):
        self.assertEqual(parse_turkish_number("12,5"), 12.5)

    def test_turkish_headers_and_grouping(self):
        raw = ("Tarih;Hipodrom;Koşu No;At No;At Adı;Kilo;Jokey;recent_form\n"
               "23.12.2026;İstanbul;1;3;Örnek At;56,5;Jokey A;80\n"
               "23.12.2026;İstanbul;1;4;Diğer At;58;Jokey B;70\n").encode("utf-8")
        parsed = read_race_csv(raw, FACTOR_WEIGHTS)
        self.assertEqual(parsed["race_count"], 1)
        self.assertEqual(parsed["row_count"], 2)
        self.assertEqual(parsed["races"][0]["venue"], "İstanbul")
        self.assertEqual(parsed["races"][0]["horses"][0]["factors"]["recent_form"], 80.0)

if __name__ == "__main__":
    unittest.main()
