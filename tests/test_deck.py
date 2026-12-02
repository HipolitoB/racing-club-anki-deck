import sqlite3
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from build_racing_deck import build_apkg
from championships_data import CHAMPIONSHIP_CARDS


class TestRacingClubDeck(unittest.TestCase):
    def test_championship_dataset_completeness(self) -> None:
        titles = [c["title"] for c in CHAMPIONSHIP_CARDS]
        self.assertGreaterEqual(len(titles), 18)
        self.assertTrue(any("1967" in t for t in titles))
        self.assertTrue(any("2024" in t for t in titles))
        self.assertTrue(any("2025" in t for t in titles))

    def test_apkg_archive_and_sqlite_schema(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "racing_test.apkg"
            build_apkg(out)
            self.assertTrue(out.exists())
            with zipfile.ZipFile(out, "r") as zf:
                names = set(zf.namelist())
                self.assertIn("collection.anki2", names)
                self.assertIn("media", names)
                zf.extract("collection.anki2", td)
            conn = sqlite3.connect(Path(td) / "collection.anki2")
            notes_cnt = conn.execute("SELECT COUNT(*) FROM notes").fetchone()[0]
            cards_cnt = conn.execute("SELECT COUNT(*) FROM cards").fetchone()[0]
            conn.close()
            self.assertEqual(notes_cnt, len(CHAMPIONSHIP_CARDS))
            self.assertEqual(cards_cnt, len(CHAMPIONSHIP_CARDS))


if __name__ == "__main__":
    unittest.main()
