"""SQLite storage for LabelLens reference records."""
import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / "data" / "labellens.sqlite3"
SEED_PATH = ROOT / "data" / "references.json"


def connect():
    DB_PATH.parent.mkdir(exist_ok=True)
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize():
    seed = json.loads(SEED_PATH.read_text(encoding="utf-8"))
    with connect() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS label_items (
            id INTEGER PRIMARY KEY,
            category TEXT NOT NULL CHECK(category IN ('cosmetic', 'textile')),
            name TEXT NOT NULL,
            aliases TEXT NOT NULL DEFAULT '[]',
            description TEXT NOT NULL,
            source_name TEXT NOT NULL,
            source_url TEXT NOT NULL,
            UNIQUE(category, name)
        )""")
        for category, records in seed.items():
            db.executemany("""INSERT INTO label_items
                (category, name, aliases, description, source_name, source_url)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(category, name) DO UPDATE SET
                aliases=excluded.aliases, description=excluded.description,
                source_name=excluded.source_name, source_url=excluded.source_url""",
                [(category, row["name"], json.dumps(row["aliases"], ensure_ascii=False),
                  row["description"], row["source_name"], row["source_url"])
                 for row in records])


def search(category, text):
    if category not in ("cosmétique", "textile", "cosmetic"):
        category = "textile"
    db_category = "cosmetic" if category in ("cosmétique", "cosmetic") else "textile"
    terms = [term.strip(" ,;:()[]{}") for term in text.split(",") if term.strip(" ,;:()[]{}")]
    with connect() as db:
        rows = db.execute("SELECT * FROM label_items WHERE category=? ORDER BY name", (db_category,)).fetchall()
    results = []
    for row in rows:
        aliases = json.loads(row["aliases"])
        searchable = [row["name"], *aliases]
        if any(term.casefold() in option.casefold() or option.casefold() in term.casefold()
               for term in terms for option in searchable):
            results.append({"name": row["name"], "description": row["description"],
                            "source_name": row["source_name"], "source_url": row["source_url"]})
    return results
