"""Tests of src/churn.py with invented customers. They never read data/.

Run from the project folder: python -m unittest discover tests
"""
import json
import sys
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import churn

COLUMNS = ["msno", "transaction_date", "membership_expire_date", "is_cancel", "actual_amount_paid", "payment_method_id",
           "payment_plan_days", "plan_list_price", "is_auto_renew"]


def row(name, paid, ends, cancel=0, amount=149, method=41, plan=30, price=149, auto=1):
    return name, paid, ends, cancel, amount, method, plan, price, auto


class ChurnTest(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.rows, self.members = f"{self.folder.name}/rows.parquet", f"{self.folder.name}/members.csv"
        self.con = duckdb.connect()

    def tearDown(self):
        self.con.close()
        self.folder.cleanup()

    def save(self, rows):
        table = pd.DataFrame(rows, columns=COLUMNS)
        self.con.register("invented", table)
        self.con.execute(f"""COPY (SELECT * REPLACE (transaction_date::DATE AS transaction_date,
            membership_expire_date::DATE AS membership_expire_date) FROM invented) TO '{self.rows}' (FORMAT parquet)""")
        pd.DataFrame({"msno": table["msno"].unique()}).assign(city=1, registered_via=7).to_csv(self.members, index=False)
        churn.use_transactions(self.con, self.rows)

    def labels(self, rows, limit=30):
        """Every customer pays on 10 November until 10 December, and then does what `rows` says."""
        names = {r[0] for r in rows} | {"never paid again"}
        self.save([row(n, date(2016, 11, 10), date(2016, 12, 10)) for n in names] + rows)
        churn.label_month(self.con, "2016-12", limit)
        return dict(self.con.sql("SELECT msno, is_churn FROM labels").fetchall())

    def test_churn_rule(self):
        end = date(2016, 12, 10)
        got = self.labels([
            row("renewed", end, date(2017, 1, 10)),
            row("paid on day 30", end + timedelta(30), date(2017, 2, 9)),
            row("paid on day 31", end + timedelta(31), date(2017, 2, 10)),
            row("paid zero", end, date(2017, 1, 10), amount=0),
            row("paid and cancelled", date(2016, 12, 9), date(2017, 1, 10)),
            row("paid and cancelled", date(2016, 12, 12), date(2016, 12, 12), cancel=1),
        ])
        self.assertEqual(got, {"never paid again": 1, "renewed": 0, "paid on day 30": 0, "paid on day 31": 1,
                               "paid zero": 1, "paid and cancelled": 1})

    def test_other_limits(self):
        late = [row("paid on day 45", date(2016, 12, 10) + timedelta(45), date(2017, 2, 24))]
        self.assertEqual([self.labels(late, limit)["paid on day 45"] for limit in (30, 44, 45, 60)], [1, 1, 0, 0])

    def test_early_renewal_is_not_in_the_list(self):
        got = self.labels([row("renewed early", date(2016, 11, 20), date(2017, 1, 10))])
        self.assertNotIn("renewed early", got)

    def test_features_do_not_use_the_future(self):
        past = [row("a", date(2016, 11, 10), date(2016, 12, 10))]
        self.save(past)
        churn.build_features(self.con, "2016-12", self.members)
        before = self.con.sql("SELECT * FROM features").fetchall()
        self.save(past + [row("a", date(2016, 12, 1), date(2017, 1, 10), amount=999)])
        churn.build_features(self.con, "2016-12", self.members)
        self.assertEqual(before, self.con.sql("SELECT * FROM features").fetchall())
        self.assertEqual(len(before), 1)

    def test_training_months(self):
        months = [str(m) for m in pd.period_range("2016-07", "2017-02", freq="M")]
        last = lambda month, limit: churn.allowed_months(month, months, limit)[-1]
        self.assertEqual([last("2016-12", 30), last("2017-01", 30), last("2017-02", 30), last("2017-03", 30)],
                         ["2016-10", "2016-11", "2016-12", "2016-12"])
        self.assertEqual([last("2016-12", 45), last("2017-01", 45), last("2016-12", 60)], ["2016-09", "2016-10", "2016-09"])

    def test_top_5(self):
        prob = np.arange(100) / 100
        self.assertEqual(list(np.flatnonzero(churn.select_top(prob))), [95, 96, 97, 98, 99])
        self.assertAlmostEqual(churn.share_ties(np.array([0.9] * 2 + [0.5] * 98)).sum(), 5)

    def test_same_as_notebook_08(self):
        """Run the SQL of notebook 08 and of this module on 3,000 random invented customers."""
        rng, rows = np.random.default_rng(1), []
        for i in range(3000):
            paid = date(2016, 9, 1) + timedelta(int(rng.integers(0, 90)))
            for _ in range(int(rng.integers(1, 6))):
                plan = int(rng.choice([7, 30, 30, 30, 90]))
                cancel = int(rng.random() < 0.15)
                ends = paid + timedelta(int(rng.integers(-3, 3)) if cancel else plan)
                rows.append(row(f"c{i}", paid, ends, cancel, int(rng.choice([0, 99, 149, 149])), int(rng.choice([38, 41])),
                                plan, int(rng.choice([99, 149])), int(rng.random() < 0.8)))
                paid += timedelta(int(rng.choice([0, 1, 28, 30, 31, 45, 65])))
        self.save(rows)
        notebook = json.loads((ROOT / "notebooks/08_final_test.ipynb").read_text())
        code = next("".join(c["source"]) for c in notebook["cells"] if c["cell_type"] == "code" and "def label_month" in "".join(c["source"]))
        self.assertIn("../data/members_v3.csv", code)
        old = {"con": self.con, "ROWS": self.rows}
        exec(code.replace("../data/members_v3.csv", self.members), old)
        for month in ["2016-10", "2016-11", "2016-12"]:
            tables = {}
            old["use_transactions"]()
            old["label_month"](f"{month}-01")
            old["build_features"](month)
            tables["old"] = [self.con.sql(f"SELECT * FROM {t} ORDER BY msno").fetchall() for t in ("labels", "features")]
            churn.use_transactions(self.con, self.rows)
            churn.label_month(self.con, month)
            churn.build_features(self.con, month, self.members)
            tables["new"] = [self.con.sql(f"SELECT * FROM {t} ORDER BY msno").fetchall() for t in ("labels", "features")]
            self.assertGreater(len(tables["old"][0]), 100)
            self.assertEqual({r[-1] for r in tables["old"][0]}, {0, 1})
            self.assertEqual(tables["old"], tables["new"])


if __name__ == "__main__":
    unittest.main()
