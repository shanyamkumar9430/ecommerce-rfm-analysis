"""RFM (Recency, Frequency, Monetary) analysis functions.

RFM is a simple way to group customers:
- Recency: how many days since their last order (smaller is better)
- Frequency: how many orders they placed (bigger is better)
- Monetary: how much money they spent in total (bigger is better)
"""

import pandas as pd


def clean_transactions(df):
    """Keep only completed, valid orders and parse the dates."""
    df = df.copy()
    df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
    df = df.dropna(subset=["customer_id", "order_date"])
    df = df[df["status"] == "completed"]
    df = df[df["amount"] > 0]
    return df.reset_index(drop=True)


def compute_rfm(df, snapshot_date=None):
    """One row per customer with recency, frequency and monetary values."""
    if snapshot_date is None:
        snapshot_date = df["order_date"].max() + pd.Timedelta(days=1)
    snapshot_date = pd.Timestamp(snapshot_date)

    rfm = df.groupby("customer_id").agg(
        last_order=("order_date", "max"),
        frequency=("order_id", "nunique"),
        monetary=("amount", "sum"),
    )
    rfm["recency_days"] = (snapshot_date - rfm["last_order"]).dt.days
    rfm = rfm.drop(columns=["last_order"]).reset_index()
    rfm["monetary"] = rfm["monetary"].round(2)
    return rfm


def _score(series, higher_is_better=True):
    """Score customers 1 to 5 using quintiles.

    Ranking first (method='first') avoids the error pandas gives when
    many customers share the same frequency value.
    """
    ranks = series.rank(method="first")
    scores = pd.qcut(ranks, 5, labels=[1, 2, 3, 4, 5]).astype(int)
    if not higher_is_better:
        scores = 6 - scores
    return scores


def add_scores(rfm):
    rfm = rfm.copy()
    rfm["r_score"] = _score(rfm["recency_days"], higher_is_better=False)
    rfm["f_score"] = _score(rfm["frequency"], higher_is_better=True)
    rfm["m_score"] = _score(rfm["monetary"], higher_is_better=True)
    rfm["rfm_score"] = (
        rfm["r_score"].astype(str)
        + rfm["f_score"].astype(str)
        + rfm["m_score"].astype(str)
    )
    return rfm


def assign_segment(row):
    r, f, m = row["r_score"], row["f_score"], row["m_score"]
    if r >= 4 and f >= 4 and m >= 4 and (r + f + m) >= 14:
        return "Champions"
    if r <= 2 and f >= 3:
        return "At Risk"
    if f >= 4 and r >= 3:
        return "Loyal Customers"
    if r >= 4 and row["frequency"] == 1:
        return "New Customers"
    if r >= 4 and f >= 2:
        return "Potential Loyalists"
    if r <= 2:
        return "Hibernating"
    return "Regular Customers"


def add_segments(rfm):
    rfm = rfm.copy()
    rfm["segment"] = rfm.apply(assign_segment, axis=1)
    return rfm


def segment_summary(rfm):
    """Customers, revenue and averages for every segment."""
    summary = rfm.groupby("segment").agg(
        customers=("customer_id", "nunique"),
        revenue=("monetary", "sum"),
        avg_recency_days=("recency_days", "mean"),
        avg_frequency=("frequency", "mean"),
        avg_monetary=("monetary", "mean"),
    )
    summary["revenue_share_pct"] = (
        summary["revenue"] / summary["revenue"].sum() * 100
    ).round(2)
    summary = summary.round(2).sort_values("revenue", ascending=False)
    return summary.reset_index()


def monthly_revenue(df):
    df = df.copy()
    df["month"] = df["order_date"].dt.to_period("M").dt.to_timestamp()
    monthly = df.groupby("month").agg(
        orders=("order_id", "nunique"), revenue=("amount", "sum")
    )
    return monthly.reset_index()


def category_revenue(df):
    category = df.groupby("category").agg(
        orders=("order_id", "nunique"), revenue=("amount", "sum")
    )
    category["avg_order_value"] = (category["revenue"] / category["orders"]).round(2)
    return category.round(2).sort_values("revenue", ascending=False).reset_index()
