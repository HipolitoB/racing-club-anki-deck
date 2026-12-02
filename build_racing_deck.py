"""Zero-dependency stdlib Anki .apkg generator for Racing Club championships."""

from __future__ import annotations

import argparse
import hashlib
import json
import sqlite3
import tempfile
import time
import zipfile
from pathlib import Path

from championships_data import CHAMPIONSHIP_CARDS

DECK_ID = 1765001967001
MODEL_ID = 1765001967002

MODEL_CSS = """
.card {
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Arial, sans-serif;
  text-align: center;
  color: #0b2239;
  background: #f0f9ff;
  padding: 22px;
}
.badge {
  display: inline-block;
  background: #0ea5e9;
  color: #ffffff;
  font-weight: 700;
  font-size: 12px;
  padding: 4px 10px;
  border-radius: 999px;
  margin-bottom: 10px;
  letter-spacing: 0.4px;
}
.title { font-size: 22px; font-weight: 800; color: #0b2239; margin: 8px 0; }
.meta { font-size: 15px; font-weight: 600; color: #0369a1; margin-bottom: 10px; }
.detail { font-size: 15px; line-height: 1.5; color: #1e293b; }
"""


def _guid(seed: str) -> str:
    return hashlib.sha1(seed.encode("utf-8")).hexdigest()[:10]


def build_apkg(output_path: Path, deck_name: str = "Racing Club — Títulos Oficiales") -> Path:
    """Compile all CHAMPIONSHIP_CARDS into an Anki .apkg archive."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    now_ms = int(time.time() * 1000)
    now_sec = int(time.time())

    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "collection.anki2"
        conn = sqlite3.connect(db_path)
        cur = conn.cursor()

        cur.executescript(
            """
            CREATE TABLE col (
                id integer primary key, crt integer not null, mod integer not null,
                scm integer not null, ver integer not null, dty integer not null,
                usn integer not null, ls integer not null, conf text not null,
                models text not null, decks text not null, dconf text not null, tags text not null
            );
            CREATE TABLE notes (
                id integer primary key, guid text not null, mid integer not null,
                mod integer not null, usn integer not null, tags text not null,
                flds text not null, sfld integer not null, csum integer not null,
                flags integer not null, data text not null
            );
            CREATE TABLE cards (
                id integer primary key, nid integer not null, did integer not null,
                ord integer not null, mod integer not null, usn integer not null,
                type integer not null, queue integer not null, due integer not null,
                ivl integer not null, factor integer not null, reps integer not null,
                lapses integer not null, left integer not null, odue integer not null,
                odid integer not null, flags integer not null, data text not null
            );
            CREATE TABLE revlog (
                id integer primary key, cid integer not null, usn integer not null,
                ease integer not null, ivl integer not null, lastIvl integer not null,
                factor integer not null, time integer not null, type integer not null
            );
            CREATE TABLE graves (usn integer not null, oid integer not null, type integer not null);
            """
        )

        models = {
            str(MODEL_ID): {
                "id": MODEL_ID,
                "name": "RacingClubChampionship",
                "type": 0,
                "mod": now_sec,
                "usn": -1,
                "sortf": 0,
                "did": DECK_ID,
                "tmpls": [
                    {
                        "name": "Título",
                        "ord": 0,
                        "qfmt": '<div class="badge">{{Category}}</div><div class="title">{{Title}}</div>',
                        "afmt": '{{FrontSide}}<hr><div class="meta">{{Year}} · {{Coach}}</div><div class="detail">{{Detail}}</div>',
                        "bqfmt": "",
                        "bafmt": "",
                        "did": None,
                    }
                ],
                "flds": [
                    {"name": "Title", "ord": 0, "sticky": False, "rtl": False, "font": "Arial", "size": 20},
                    {"name": "Category", "ord": 1, "sticky": False, "rtl": False, "font": "Arial", "size": 14},
                    {"name": "Year", "ord": 2, "sticky": False, "rtl": False, "font": "Arial", "size": 16},
                    {"name": "Coach", "ord": 3, "sticky": False, "rtl": False, "font": "Arial", "size": 16},
                    {"name": "Detail", "ord": 4, "sticky": False, "rtl": False, "font": "Arial", "size": 16},
                ],
                "css": MODEL_CSS,
                "latexPre": "",
                "latexPost": "",
            }
        }

        decks = {
            "1": {"id": 1, "name": "Default", "mod": now_sec, "usn": -1, "lrnToday": [0, 0], "revToday": [0, 0], "newToday": [0, 0], "timeToday": [0, 0], "collapsed": False, "desc": "", "dyn": 0, "conf": 1},
            str(DECK_ID): {"id": DECK_ID, "name": deck_name, "mod": now_sec, "usn": -1, "lrnToday": [0, 0], "revToday": [0, 0], "newToday": [0, 0], "timeToday": [0, 0], "collapsed": False, "desc": "Historia oficial de campeonatos de Racing Club", "dyn": 0, "conf": 1},
        }

        dconf = {
            "1": {
                "id": 1,
                "name": "Default",
                "new": {"bury": True, "delays": [1, 10], "initialFactor": 2500, "ints": [1, 4, 7], "order": 1, "perDay": 20},
                "rev": {"bury": True, "ease4": 1.3, "fuzz": 0.05, "ivlFct": 1.0, "maxIvl": 36500, "minSpace": 1, "perDay": 200},
                "lapse": {"delays": [10], "leechAction": 0, "leechFails": 8, "minInt": 1, "mult": 0.0},
                "maxTaken": 60,
                "timer": 0,
                "autoplay": True,
                "replayq": True,
                "mod": 0,
                "usn": 0,
            }
        }

        cur.execute(
            "INSERT INTO col VALUES (1, ?, ?, ?, 11, 0, 0, 0, ?, ?, ?, ?, '{}')",
            (now_sec, now_ms, now_ms, json.dumps({}), json.dumps(models), json.dumps(decks), json.dumps(dconf)),
        )

        for idx, card in enumerate(CHAMPIONSHIP_CARDS, start=1):
            nid = now_ms + idx
            cid = now_ms + 10000 + idx
            flds = "\x1f".join([card["title"], card["category"], card["year"], card["coach_or_key"], card["detail"]])
            csum = int(hashlib.sha1(card["title"].encode("utf-8")).hexdigest()[:8], 16)
            cur.execute(
                "INSERT INTO notes VALUES (?, ?, ?, ?, -1, 'racing-club', ?, ?, ?, 0, '')",
                (nid, _guid(card["title"]), MODEL_ID, now_sec, flds, idx, csum),
            )
            cur.execute(
                "INSERT INTO cards VALUES (?, ?, ?, 0, ?, -1, 0, 0, ?, 0, 0, 0, 0, 0, 0, 0, 0, '')",
                (cid, nid, DECK_ID, now_sec, idx),
            )

        conn.commit()
        conn.close()

        with zipfile.ZipFile(output_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            zf.write(db_path, "collection.anki2")
            zf.writestr("media", "{}")

    return output_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Build Racing Club Championships .apkg deck")
    parser.add_argument("--output", type=Path, default=Path("Racing_Club_Championships.apkg"))
    args = parser.parse_args()
    out = build_apkg(args.output)
    print(f"Built {out} with {len(CHAMPIONSHIP_CARDS)} cards.")


if __name__ == "__main__":
    main()
