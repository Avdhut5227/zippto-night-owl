# Zippto Night Owl: are late-night orders making or losing money?

India AI Open, Round 2 (Data Analyst, Gen AI). Solo project by Avdhut Ghadge.

**Links**
- Live dashboard: https://zippto-night-owl-yyvnmsugjjw3mndxtqiz5g.streamlit.app
- Report with CFO memo: **ADD YOUR REPORT LINK HERE**
- AI usage notes: [ai_log.md](ai_log.md)

## What this project answers

Zippto launched midnight-to-4 AM delivery in 4 cities and waived the delivery fee for a random half of users. The question is whether night orders make or lose money, and whether free delivery is worth keeping.

**Findings (delivered orders since launch, 28 Sep 2026)**
- Night orders lose **₹21.52 each**; day orders earn **₹97.17**. Night earns ₹48.71 per order before store cost, but the fixed store cost works out to ₹70.23 per night order.
- Free night delivery raised orders per user by **14.9%**, did not significantly change conversion or order value, and cut margin per night order by **₹24.73**. The lift fell from +37% in week 1 to about 0% in week 8.
- Bengaluru and Mumbai run near break-even at night (45 and 40 orders per store per night); Gurugram and Hyderabad run at about 23.
- Recommendation: end free night delivery, keep night in Bengaluru and Mumbai on probation, pause it in Gurugram and Hyderabad.

## Repository layout

```
.
├── sql/
│   ├── 01_clean.sql          # cleaning pipeline (M1)
│   └── 02_questions.sql      # margins and the 12 questions (M2, M3)
├── run_cleaning.py           # runs 01_clean.sql, prints cleaning counts (Q1, Q10, Q11)
├── run_questions.py          # runs 02_questions.sql, prints answers to the questions
├── run_experiment.py         # free delivery experiment analysis (M4)
├── run_scenarios.py          # night profit by city if nobody had free delivery (M6)
├── build_dashboard_data.py   # builds dashboard/orders.parquet
├── dashboard/
│   ├── app.py                # Streamlit dashboard (M5)
│   ├── orders.parquet        # cleaned order-level data for the dashboard
│   └── requirements.txt
├── verify.py                 # manual checks used for the AI log
└── ai_log.md                 # where AI helped, how I checked it, where it was wrong (M7)
```

## How to reproduce

1. Install the libraries:
   ```
   pip install duckdb pandas numpy scipy streamlit pyarrow
   ```
2. Put the competition CSV files (`orders.csv`, `customers.csv`, `stores.csv`, `riders.csv`, `experiment_assignment.csv`, `cost_rider_by_hour.csv`) in a `data/` folder. The raw data is not committed to this repo.
3. Run in this order:
   ```
   python run_cleaning.py
   python run_questions.py
   python run_experiment.py
   python run_scenarios.py
   python build_dashboard_data.py
   streamlit run dashboard/app.py
   ```

## Method notes

**Cleaning (M1)**
- Night means orders placed 00:00 to 04:00 **IST**. Timestamps from the legacy system arrive in UTC and are converted to IST (+5:30) before anything else.
- City names (13 spellings) are mapped to Mumbai, Bengaluru, Gurugram and Hyderabad.
- Duplicate rows are removed, keeping one row per order ID and status.
- Test orders are removed.
- Refunds are stored as negative rows with `-R` added to the order ID. They are joined back to the original order and counted at the original order's time.

**Unit economics (M2)**
- Net revenue = 22% of (GMV − discount) + delivery fee.
- Costs: rider cost by hour, ₹7 packaging, and ₹2,300 per night-enabled store per night. The store cost is counted for all 16 stores on all 56 nights since launch, including store-nights with no orders.
- Refunds are not deducted from margin because the cost sheet's revenue formula does not include them. With the margin on refunded goods deducted, night is −₹24.36 and day ₹94.88.

**Experiment (M4)**
- Randomisation checks: group sizes, city mix, past orders and past GMV.
- Per-user effects with 95% confidence intervals; per-order metrics use a delta-method standard error because one user can place several orders.
- Weekly lift to check for a novelty effect.

**Dashboard (M5)**
- The night store cost is spread over each city's night orders in the week, so margin for a single hour or experiment group includes an allocated share of that cost.
- Repeat rate is the share of customers with two or more orders within the current filters. In the hour drill-down it is therefore lower for later hours.

## Limitations

- Eight weeks of post-launch data is short for judging a habit.
- The "no free delivery" scenario is a projection that assumes all users behave like the control group.
- Daytime behaviour of night users is not analysed, so night's value may be understated.
- Bonus items (night demand forecast, "ask the data" chat) are not done.
