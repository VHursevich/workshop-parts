from pathlib import Path
import unittest, json, sqlite3, random
from workshop.recipe import load, parse, unique
from workshop.plan import plan, capacity


class Batch(unittest.TestCase):
    def setUp(self):
        self.file = Path("examples/batch.json")
        self.data = json.loads(self.file.read_text())
        self.recipe = load(self.file)

    def test_shared_stock(self):
        r = plan(*self.recipe)
        self.assertEqual(
            (r["total_cents"], r["days"], r["critical"]),
            (2100, 7, ["board", "seat", "stool"]),
        )
        self.assertEqual(r["parts"]["screw"]["parents"], dict(seat=8, brace=8))
        self.assertEqual(r["parts"]["screw"]["leftover"], 11)

    def test_on_hand(self):
        self.data["build"] = {"brace": 1}
        r = plan(*parse(self.data))
        self.assertEqual((r["days"], r["total_cents"], len(r["parts"])), (0, 0, 1))

    def test_budget(self):
        self.assertEqual(capacity(*self.recipe, 2099, 100)["bundles"], 0)
        self.assertEqual(capacity(*self.recipe, 4785, 100)["bundles"], 2)
        self.assertTrue(capacity(*self.recipe, 100000, 1)["at_limit"])

    def test_cycle(self):
        self.data["parts"]["seat"]["components"]["stool"] = 1
        with self.assertRaisesRegex(ValueError, "cycle"):
            parse(self.data)

    def test_unknown(self):
        self.data["build"]["glue"] = 2
        with self.assertRaisesRegex(ValueError, "unknown"):
            parse(self.data)

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            unique([("screw", 1), ("screw", 3)])

    def test_sql_oracle(self):
        rng = random.Random(44)
        for _ in range(50):
            # Mirror random acyclic assemblies in the original recursive SQL query.
            with sqlite3.connect(":memory:") as db:
                db.executescript(Path("sample.sql").read_text().split("INSERT")[0])
                parts = {}
                for i in range(1, 9):
                    components = {
                        str(j): rng.randint(1, 3)
                        for j in range(i + 1, 9)
                        if rng.random() < 0.45
                    }
                    db.execute("INSERT INTO parts VALUES (?,?)", (i, str(i)))
                    db.executemany(
                        "INSERT INTO edges VALUES (?,?,?)",
                        [(i, int(k), v) for k, v in components.items()],
                    )
                    parts[str(i)] = dict(
                        name=str(i),
                        **(
                            dict(components=components) if components else dict(cents=1)
                        ),
                    )
                db.execute("INSERT INTO job VALUES(1,2)")
                oracle = dict(db.execute(Path("explode.sql").read_text()))
                actual = plan(*parse(dict(parts=parts, build={"1": 2})))
                self.assertEqual(
                    oracle,
                    {
                        k: v["units"]
                        for k, v in actual["parts"].items()
                        if v["action"] == "buy"
                    },
                )
