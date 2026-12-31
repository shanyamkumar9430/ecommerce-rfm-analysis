"""Run the full RFM analysis: clean, score, segment, chart, save."""

import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from rfm_analysis import (
    add_scores,
    add_segments,
    category_revenue,
    clean_transactions,
    compute_rfm,
    monthly_revenue,
    segment_summary,
)

SNAPSHOT_DATE = "2026-12-31"


def save_charts(summary, monthly, category, rfm):
    os.makedirs("charts", exist_ok=True)

    plt.figure(figsize=(9, 5))
    plt.bar(summary["segment"], summary["customers"], color="#4C72B0")
    plt.title("Customers in each RFM segment")
    plt.ylabel("Customers")
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()
    plt.savefig("charts/customers_by_segment.png", dpi=120)
    plt.close()

    plt.figure(figsize=(9, 5))
    plt.bar(summary["segment"], summary["revenue_share_pct"], color="#55A868")
    plt.title("Revenue share by segment (%)")
    plt.ylabel("Share of revenue (%)")
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()
    plt.savefig("charts/revenue_share_by_segment.png", dpi=120)
    plt.close()

    plt.figure(figsize=(9, 5))
    plt.plot(monthly["month"], monthly["revenue"], marker="o", color="#C44E52")
    plt.title("Monthly revenue in 2026")
    plt.ylabel("Revenue (Rs)")
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()
    plt.savefig("charts/monthly_revenue.png", dpi=120)
    plt.close()

    plt.figure(figsize=(9, 5))
    plt.bar(category["category"], category["revenue"], color="#8172B2")
    plt.title("Revenue by product category")
    plt.ylabel("Revenue (Rs)")
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()
    plt.savefig("charts/revenue_by_category.png", dpi=120)
    plt.close()


def main():
    raw = pd.read_csv("data/transactions.csv")
    print(f"Raw transactions: {len(raw)}")

    clean = clean_transactions(raw)
    print(f"Completed valid orders used: {len(clean)}")
    print(f"Customers: {clean['customer_id'].nunique()}")
    print(f"Total revenue: Rs {clean['amount'].sum():,.2f}")

    rfm = compute_rfm(clean, snapshot_date=SNAPSHOT_DATE)
    rfm = add_segments(add_scores(rfm))

    summary = segment_summary(rfm)
    monthly = monthly_revenue(clean)
    category = category_revenue(clean)

    print("\nSegment summary:")
    print(summary.to_string(index=False))
    print("\nRevenue by category:")
    print(category.to_string(index=False))
    print("\nMonthly revenue:")
    print(monthly.to_string(index=False))

    os.makedirs("outputs", exist_ok=True)
    rfm.sort_values("monetary", ascending=False).to_csv(
        "outputs/customer_rfm_segments.csv", index=False
    )
    summary.to_csv("outputs/segment_summary.csv", index=False)

    save_charts(summary, monthly, category, rfm)
    print("\nSaved outputs/customer_rfm_segments.csv, outputs/segment_summary.csv")
    print("Saved 4 charts in charts/")


if __name__ == "__main__":
    main()
