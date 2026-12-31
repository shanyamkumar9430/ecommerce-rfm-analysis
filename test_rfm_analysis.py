import unittest

import pandas as pd

from generate_data import generate_transactions
from rfm_analysis import (
    add_scores,
    add_segments,
    assign_segment,
    category_revenue,
    clean_transactions,
    compute_rfm,
    monthly_revenue,
    segment_summary,
)


def small_orders():
    return pd.DataFrame(
        [
            {"order_id": 1, "customer_id": "A", "order_date": "2026-12-20",
             "category": "Books", "city": "Jaipur", "amount": 500, "status": "completed"},
            {"order_id": 2, "customer_id": "A", "order_date": "2026-12-25",
             "category": "Books", "city": "Jaipur", "amount": 700, "status": "completed"},
            {"order_id": 3, "customer_id": "B", "order_date": "2026-06-01",
             "category": "Fashion", "city": "Delhi", "amount": 999, "status": "cancelled"},
            {"order_id": 4, "customer_id": "B", "order_date": "2026-12-01",
             "category": "Fashion", "city": "Delhi", "amount": 300, "status": "completed"},
        ]
    )


class TestRfmAnalysis(unittest.TestCase):
    def test_cleaning_removes_cancelled_orders(self):
        clean = clean_transactions(small_orders())
        self.assertEqual(len(clean), 3)

    def test_cleaning_removes_bad_amount_and_missing_customer(self):
        df = small_orders()
        df.loc[len(df)] = [5, None, "2026-12-10", "Home", "Pune", 400, "completed"]
        df.loc[len(df)] = [6, "C", "2026-12-10", "Home", "Pune", -50, "completed"]
        clean = clean_transactions(df)
        self.assertEqual(len(clean), 3)

    def test_rfm_values_for_one_customer(self):
        clean = clean_transactions(small_orders())
        rfm = compute_rfm(clean, snapshot_date="2026-12-31")
        a = rfm[rfm["customer_id"] == "A"].iloc[0]
        self.assertEqual(a["recency_days"], 6)
        self.assertEqual(a["frequency"], 2)
        self.assertEqual(a["monetary"], 1200)

    def test_scores_are_between_1_and_5(self):
        data = clean_transactions(generate_transactions(n_customers=100))
        rfm = add_scores(compute_rfm(data, snapshot_date="2026-12-31"))
        for col in ["r_score", "f_score", "m_score"]:
            self.assertTrue(rfm[col].between(1, 5).all())

    def test_recent_customer_gets_better_recency_score(self):
        data = clean_transactions(generate_transactions(n_customers=200))
        rfm = add_scores(compute_rfm(data, snapshot_date="2026-12-31"))
        most_recent = rfm.loc[rfm["recency_days"].idxmin()]
        least_recent = rfm.loc[rfm["recency_days"].idxmax()]
        self.assertGreater(most_recent["r_score"], least_recent["r_score"])

    def test_champion_rule(self):
        row = {"r_score": 5, "f_score": 5, "m_score": 5, "frequency": 15}
        self.assertEqual(assign_segment(row), "Champions")

    def test_at_risk_rule(self):
        row = {"r_score": 1, "f_score": 4, "m_score": 3, "frequency": 8}
        self.assertEqual(assign_segment(row), "At Risk")

    def test_new_customer_rule(self):
        row = {"r_score": 5, "f_score": 1, "m_score": 1, "frequency": 1}
        self.assertEqual(assign_segment(row), "New Customers")

    def test_every_customer_gets_a_segment(self):
        data = clean_transactions(generate_transactions(n_customers=100))
        rfm = add_segments(add_scores(compute_rfm(data, snapshot_date="2026-12-31")))
        self.assertEqual(rfm["segment"].isna().sum(), 0)
        self.assertEqual(len(rfm), data["customer_id"].nunique())

    def test_segment_revenue_shares_add_to_100(self):
        data = clean_transactions(generate_transactions(n_customers=200))
        rfm = add_segments(add_scores(compute_rfm(data, snapshot_date="2026-12-31")))
        summary = segment_summary(rfm)
        self.assertAlmostEqual(summary["revenue_share_pct"].sum(), 100.0, delta=0.1)

    def test_monthly_and_category_revenue_match_total(self):
        data = clean_transactions(generate_transactions(n_customers=100))
        total = round(data["amount"].sum(), 2)
        self.assertAlmostEqual(monthly_revenue(data)["revenue"].sum(), total, delta=0.01)
        self.assertAlmostEqual(category_revenue(data)["revenue"].sum(), total, delta=0.01)

    def test_generated_data_is_reproducible(self):
        first = generate_transactions(n_customers=50, seed=42)
        second = generate_transactions(n_customers=50, seed=42)
        pd.testing.assert_frame_equal(first, second)


if __name__ == "__main__":
    unittest.main()
