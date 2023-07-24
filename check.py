"""Run the example in a fresh SQLite database and compare every result row."""
from pathlib import Path
import sqlite3

with sqlite3.connect(":memory:") as db:
    db.executescript(Path("sample.sql").read_text())
    output = db.execute(Path("explode.sql").read_text())
    rows = ["\t".join(str(v) for v in row) for row in output]
    actual = "\n".join(rows) + "\n"
    print(actual, end="")
    if actual != Path("expected.tsv").read_text():
        raise SystemExit("Result differs from expected.tsv")
