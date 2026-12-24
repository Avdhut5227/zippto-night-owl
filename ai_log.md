# AI usage log

Tool used: Claude. I used it for the Round 2 analysis. Every script was run on my own machine, and I compared the outputs with what Claude had calculated.

## 21 Dec: Data cleaning (M1)
- AI help: Claude profiled `orders.csv` and wrote `sql/01_clean.sql` and `run_cleaning.py`. It found mixed UTC/IST timestamps, 13 city spellings, duplicate orders, test orders and refunds stored as negative rows with `-R` order IDs.
- My check: I ran the script and my counts matched Claude's (340,249 raw rows, 3,702 duplicates, 102,224 UTC rows, 316,981 delivered orders).

## 21 Dec: The 12 questions (M3)
- AI help: Claude wrote `sql/02_questions.sql` and `run_questions.py`.
- My check: I ran it and the output matched Claude's answers for all 12 questions.
- Decision I understood: the cost sheet's revenue formula does not mention refunds, so margin does not deduct them. The report shows the other version as a sensitivity (night −24.36, day 94.88).

## 21 Dec: Free delivery experiment (M4)
- AI help: Claude wrote `run_experiment.py`: randomisation checks, confidence intervals, and a weekly novelty check.
- My check: I ran it and my output matched Claude's (+14.85% orders per user, margin per night order −₹24.73, lift falling to 0% by week 8).

## 21–22 Dec: Dashboard (M5)
- AI help: Claude wrote `build_dashboard_data.py` and `dashboard/app.py` (Streamlit).
- My check: I ran it locally and filtered to night orders, weeks 9–16. It showed 29,343 orders, −21.52 margin and 85.72% repeat rate, the same as my query answers. I deployed it on Streamlit and opened the live link.
- Limitation I noted: repeat rate in the hour drill-down is calculated within one hour, so it looks lower for later hours. It does not mean customers repeat less.

## 23 Dec: Scenario analysis for the CFO memo (M6)
- AI help: Claude wrote `run_scenarios.py`, which estimates night profit by city if nobody had free delivery.
- My check: I ran it and the output matched (Bengaluru +72,585, Mumbai −9,080, Gurugram −222,490, Hyderabad −209,280).
- Limitation: this is a projection that assumes everyone behaves like the control group.

## 23 Dec: Manual verification (M7)
- Duplicates: I opened three duplicated order IDs (O0096506, O0270741, O0147715) in the raw data. Each appears twice with the same city, the same IST time, the same status and the same GMV, so keeping one copy is correct. O0147715 also has duplicate refund rows.
- Refund timing: the refund row for O0147715 is stamped about 6 hours after the original order. That is why refunds are attributed to the original order's time.
- Margin by hand: order O0258640 (02:56 IST, GMV 623.47, no discount, no delivery fee). Margin before store cost = 0.22 × 623.47 − 58 (rider cost at hour 2) − 7 packaging = ₹72.16. The query returned 72.1634.

## Where AI was wrong
1. Claude gave me a check query with the order ID `00258640` (zeros). The real ID is `O0258640` (letter O). The query returned an empty table. I searched with `like '%258640'` to find the real ID, and after the fix the result matched my hand calculation.
2. Claude's first scenario script failed with a SQL error (an ambiguous join on `city`). It was fixed and rerun before I used it.
3. The refund treatment was an assumption, not a fact in the data (see 21 Dec, 12 questions).

## Not done
- Bonus items: do night users order more in the day, a 4-week night demand forecast, and an "ask the data" chat.