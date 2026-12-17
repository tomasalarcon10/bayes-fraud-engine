# Sequential Bayes Fraud Engine

**How should the probability that a card payment is fraud change each time something unusual happens?** This engine starts from the base rate of fraud and updates it with Bayes' rule, one event at a time:
- a high amount;
- a merchant far from home;
- an odd hour;
- a new device.

It reports the posterior, the confusion matrix and how sensitivity and precision move with the alert threshold. It also tests the "naive" independence assumption that makes the updates so simple.

The repo has two parts. The Python engine and charts live in `src/`. Two Excel workbooks in Spanish live in `excel/`: one explains the theory and the exam traps, and one walks through the probability tree, the sequential update and the confusion matrix with native formulas.

All numbers come from `outputs/metrics.json`.

![Base rate effect](outputs/charts/base_rate_effect.png)

## Results

The data is 854,750 card payments from 1,995 cardholders in January-June 2026, generated with Sparkov (the generator behind Kaggle's "Credit Card Transactions Fraud Detection" dataset; same data as my fraud-monitor project). Probabilities are estimated on January-April (513,046 payments, 2.50% fraud) and tested on May-June (341,704 payments).

| Event | P(event given fraud) | P(event given legitimate) | Likelihood ratio |
|---|---|---|---|
| High amount (over 3 times the card's average and over USD 200) | 61.8% | 3.05% | 20.2 |
| Far from home (more than 120 km) | 25.5% | 5.57% | 4.6 |
| Odd hour (22:00-03:59) | 84.8% | 23.1% | 3.7 |
| New device (online, never used by this card) | 12.0% | 0.08% | 156 |

1. **One piece of evidence is rarely enough.**
   - 62% of frauds have a high amount, yet a payment with a high amount is fraud only 34.2% of the time. That is the gap between P(high | fraud) and P(fraud | high), and it comes from the 2.50% base rate.
   - Each further event updates the last posterior. With a high amount, far from home and at an odd hour, the probability goes from 2.50% to 34.2%, then 70.4%, then 89.7%. Seeing no new device lowers it slightly, to 88.5%.
2. **The threshold is a business decision.**
   - Flagging at a posterior of 0.5 catches 59.0% of fraud, and 61.7% of alerts are fraud.
   - A review costs about USD 5 and a missed fraud USD 542 on average. Flagging pays whenever the posterior exceeds 5 / (5 + 542) = 0.91%.
   - At that threshold the engine catches 95.5% of fraud. Only 6.2% of alerts are fraud, and 74.8% of legitimate payments pass untouched.
   - The engine ranks payments with ROC-AUC 0.943.
3. **Independence is an assumption, and the data shows where it fails.**
   - For most of the 16 event combinations, the naive posterior is close to the share of fraud observed in May-June.
   - A high amount far from home is the exception: the naive posterior says 29.3% but only 18.9% were fraud. Big purchases on trips are common among honest cardholders, so the two events are not independent given "legitimate".

![Naive vs observed](outputs/charts/naive_vs_observed.png)

![Threshold](outputs/charts/threshold_tradeoff.png)

![Bayes surface](outputs/charts/bayes_surface_3d.png)

## Excel workbooks (Spanish, `excel/`)

- **`78_Teoria_Bayes.xlsx`**, the theory:
  - each concept (complement, multiplication rule, total probability, Bayes, likelihood ratio, odds, sequential Bayes, independence vs. mutually exclusive, "at least one", sensitivity, specificity, precision) with live examples built on the project's numbers;
  - the exam traps, each with a worked example: P(A|B) vs P(B|A), the base rate, "at least k" vs "more than k", unit changes, sampling with or without replacement, rounding too early;
  - a phrase-to-formula translator;
  - the Spanish Excel functions (DISTR.BINOM.N, DISTR.HIPERGEOM.N, COMBINAT, SUMAPRODUCTO…).
- **`78_Esqueleto_Bayes.xlsx`**, the worked model:
  - the counts and Laplace-smoothed probabilities;
  - the probability tree for fraud and high amount;
  - the sequential update, with 1/0 switches and a chart;
  - both confusion matrices with every metric as a formula;
  - the base-rate table and chart;
  - six exam-style exercises in Spanish with dense context and unit traps, solved with formulas and rounded to 4 decimals.

  Every number is a formula; the inputs are in blue.

## How it works

- **Events (`src/events.py`).** The four events are computed from each card's history before the payment, so they use no information from the future.
- **Estimation (`src/bayes.py`).** P(event | fraud) and P(event | legitimate) are estimated with Laplace smoothing: one is added to each count, so no probability is exactly 0 or 1 and a single unseen event cannot force the posterior to 0% or 100%.
- **The update.** Each step is Bayes' rule with the previous posterior as the prior:
  P(F | e1..ek) = P(ek | F) P(F | e1..ek-1) / [P(ek | F) P(F | e1..ek-1) + P(ek | not F) (1 − P(F | e1..ek-1))].
  It is the same as multiplying the prior odds by each event's likelihood ratio.
- **App (`outputs/bayes_fraud_engine.html`).** Pick the events and the prior and see each step of the update. Move the threshold to see the May-June confusion matrix, sensitivity, specificity, precision and F1. The app also compares the naive posterior with the observed fraud rate for all 16 event combinations.

## Checks

- **`tests/test_bayes.py` (pytest, 7 tests):**
  - the sequential update equals one-shot Bayes with the product of likelihood ratios, for all 16 combinations;
  - the order of the events does not change the final posterior;
  - a textbook case gives 0.0999;
  - Laplace smoothing keeps every probability strictly between 0 and 1;
  - the confusion matrix counts each payment once;
  - the Excel workbook, recalculated, gives the same posterior, sensitivity and answers as Python;
  - the README's numbers match `metrics.json`.
- **`tests/parity_test.js` (Node and Playwright):**
  - `app/bayes.js` reproduces 320 posterior steps exactly and 15 confusion matrices.
  - The page in Chromium shows the same posterior and counts, with no errors.

## Development process and use of AI

I scoped the project, chose the events and decided how the Excel workbooks should prepare me for the course's exams. I built it with Claude (Anthropic) as a coding assistant. It helped write the event features, the Bayes engine, the workbooks, the app, the tests and this README. Every number here is produced by the code and checked by the tests.

## Run

```bash
pip install -r requirements.txt Faker==13.12.0
python src/generate.py && python src/data.py   # Sparkov data (~260 MB, not committed), as in fraud-monitor
python src/run.py          # outputs/metrics.json and the app
python src/excel.py        # excel/*.xlsx
python src/charts.py
pytest -q
```

## Sources

- Sparkov Data Generation, [namebrandon/Sparkov_Data_Generation](https://github.com/namebrandon/Sparkov_Data_Generation), release v0.5; Kaggle, [Credit Card Transactions Fraud Detection Dataset](https://www.kaggle.com/datasets/kartik2112/fraud-detection).
- Microsoft Excel function reference: BINOM.DIST and HYPGEOM.DIST (DISTR.BINOM.N and DISTR.HIPERGEOM.N in Spanish Excel).
