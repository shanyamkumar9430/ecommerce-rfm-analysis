# E-commerce RFM Analysis

A small Data Analyst project by Shanyam Kumar. I used Python and pandas to
group e-commerce customers with RFM analysis, so a shop can see which
customers are its best, which are new, and which are slowly going away.

## What is RFM?

- **Recency** - how many days since the customer's last order. Smaller is better.
- **Frequency** - how many orders the customer placed. Bigger is better.
- **Monetary** - total money the customer spent. Bigger is better.

Every customer gets a score from 1 to 5 for R, F and M (quintiles), and
then a segment name like Champions, Loyal Customers or At Risk.

## About the data (important)

I did not have a real shop's data, so the data is **synthetic demo data**
made by `generate_data.py` with a fixed seed (42). Please do not treat the
numbers below as real business results - they only show that the method
works. With real transaction data, the same code can be used directly.

- 3,144 transactions generated for 500 customers (Jan-Dec 2026)
- After removing cancelled orders: 3,063 completed orders, 499 customers
  (one customer had only a cancelled order, so they dropped out)
- Total revenue in the demo data: Rs 52,93,736.72
- Snapshot date for recency: 31 Dec 2026

## What I found in the demo data

| Segment | Customers | Revenue share | Avg orders | Avg spent (Rs) |
| --- | ---: | ---: | ---: | ---: |
| Champions | 85 | 51.62% | 13.53 | 32,148.87 |
| Loyal Customers | 103 | 26.00% | 8.88 | 13,360.35 |
| At Risk | 48 | 6.62% | 5.75 | 7,305.38 |
| Potential Loyalists | 43 | 6.51% | 5.35 | 8,014.57 |
| Hibernating | 152 | 4.76% | 1.89 | 1,657.26 |
| Regular Customers | 53 | 4.28% | 3.57 | 4,269.98 |
| New Customers | 15 | 0.22% | 1.00 | 764.61 |

Simple reading of this table:

- Champions are only 85 of 499 customers (about 17%) but bring 51.62% of
  revenue. Losing even a few of them would hurt a lot.
- Champions + Loyal Customers together bring 77.62% of revenue, so keeping
  repeat customers happy matters more than only chasing new ones.
- Hibernating is the biggest group (152 customers) but gives only 4.76% of
  revenue. A win-back offer may help some, but spending a lot on all of
  them may not be worth it.
- At Risk customers (48) used to buy often (5.75 orders on average) but
  have not ordered for about 96 days on average. These are the first ones
  I would try to bring back.
- In categories, Electronics brought the most revenue (Rs 15,74,610.56,
  average order Rs 3,124.23) and Books the least (Rs 3,85,163.53,
  average order Rs 753.74). Order counts were similar, so the difference
  is mostly order value.

One honest caveat: the monthly revenue chart rises and then falls because
of how I generated the demo data. It is not real seasonality, so I am not
claiming any festival or seasonal pattern from it.

## Charts

![Customers in each segment](charts/customers_by_segment.png)

![Revenue share by segment](charts/revenue_share_by_segment.png)

![Monthly revenue](charts/monthly_revenue.png)

![Revenue by category](charts/revenue_by_category.png)

## How to run

```bash
pip install -r requirements.txt
python generate_data.py   # creates data/transactions.csv
python main.py            # prints the summary, saves charts and outputs
python -m unittest test_rfm_analysis -v
```

Outputs:

- `outputs/customer_rfm_segments.csv` - every customer with R/F/M values,
  scores and segment
- `outputs/segment_summary.csv` - the segment table above
- `charts/` - 4 PNG charts

## Files

- `generate_data.py` - makes the synthetic demo data (seed 42)
- `rfm_analysis.py` - cleaning, RFM calculation, scoring, segments
- `main.py` - runs everything and saves charts/outputs
- `test_rfm_analysis.py` - 12 unit tests, all passing

## What I learned / what was tough

- The tough part was scoring frequency: many customers have the same
  number of orders, and `pd.qcut` directly on frequency gives an error
  because of duplicate edges. Ranking the values first fixed it.
- Cleaning matters before analysis. If cancelled orders are not removed,
  frequency and monetary values become wrong.
- RFM segments are rules I choose, not truth. Changing the Champion rule
  changed the segment size a lot, so segment rules should be decided with
  the business question in mind.

## Next steps I want to try

- Run the same analysis on a real public dataset
- Add a simple SQL version of the RFM query
- Track how segments change month to month (segment migration)
