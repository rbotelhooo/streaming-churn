# Which subscribers are we losing, and who should we act on first?

> **Notice:** the March results below include customers who had already renewed. A corrected analysis is in progress. The details are in [reports/decisions.md](reports/decisions.md).

A churn analysis of a music streaming service, using real data from KKBox: 21.5 million transactions and close to one million customers a month.

**Short answer:** make a cheap offer to a small, well-chosen group. Contacting the 5% of customers with the highest predicted risk reaches 41% of the customers who leave. A simple rule reaches 26%. Offering a discount to everyone loses money in every scenario I tested.

![Test results](reports/test_results.png)

The two-page report for a non-technical reader is in [reports/report.md](reports/report.md).

## Results on the test month

The model was trained on subscriptions ending in February 2017 and tested once on those ending in March 2017. The [decisions](reports/decisions.md) were written down before the test was opened.

| Contacting 5% of customers | Simple rule | Model |
|---|---|---|
| Churners reached | 26.4% (26.1 to 26.7) | **40.8%** (40.4 to 41.1) |
| Contacted customers who did leave | 42.6% | **65.8%** |

| All customers | Simple rule | Model |
|---|---|---|
| Log loss (lower is better) | 0.221 | **0.199** |
| PR-AUC (higher is better) | 0.295 | **0.521** |

Intervals are 95% bootstrap intervals. The simple rule is the churn rate by auto-renew status and whether the last transaction was a cancellation.

**What went less well:** the model predicted 5.6% churn and the real figure was 8.1%. It still ranked customers well, but its probabilities were too low, because February was a calmer month. It would need recalibrating every month.

## What the data shows

Customers whose subscription ended in February:

| Group | Customers | Churn |
|---|---|---|
| Last transaction was a cancellation | 3,600 | 57.6% |
| No auto-renew | 106,380 | 30.4% |
| Auto-renew on | 771,497 | 2.1% |

- The first two groups are 12.5% of customers and 68% of all churn.
- In March, customers who were not in the February group were 9% of customers and 43% of churn.

This does not show that turning on auto-renew reduces churn. Customers who turn it on may already be more loyal.

## Does listening data help?

Only a little. This is what the model gains, when contacting 5% of customers, if the last 60 days of listening are added to the payment history:

| Extra churners reached | Gain in points | 95% interval |
|---|---|---|
| February (validation) | 2.7 | 2.1 to 3.4 |
| March | 0.75 | 0.55 to 0.97 |

March had already been used once as the test month, so this is a confirmation and not a clean test. The payment-only model reaches 40.8% of churners in the main test and 40.7% in notebook 3, because it was trained again with the rows in a different order.

**Recommendation:** start with payment history only. Add listening data only if it is already processed for other uses.

Two groups stand out among the February customers:

- **No auto-renew and no recorded use in 60 days:** 93% of them left, but they were only 835 people.
- **Auto-renew on and no recorded use in 60 days:** 180,212 customers, and only 3.2% left. Contacting them could remind them to cancel, so any message should be tested first.

## Method

1. **SQL in DuckDB** turns the transactions into one row per customer, using only what was known on the cutoff date.
2. **Population:** active subscriptions that end in the following month, 881,477 for training and 947,183 for the test.
3. **Models:** the average, the simple rule, logistic regression and LightGBM, compared on 20% of the February customers and logged in MLflow.
4. **Value:** expected payments over the next 12 months, by type of plan.
5. **Decision:** five contact strategies compared by profit, across 16 combinations of offer cost and success rate.
6. **Experiment:** the design of an A/B test, because a churn model cannot say whether an offer works.

## Limitations

- **One test month.** The intervals cover chance within March, not differences between months.
- **Small changes between runs.** The order of the rows is not fixed, and a few ties between transactions are broken at random, so a full run can give slightly different numbers. With 5% of customers contacted, the model reached 43.2% and 42.1% of churners in two February splits, and 40.8% and 40.7% in two March runs. The simple rule gives the same score to many customers, so its results can change by up to half a point.
- **Late labels.** Knowing who left in February takes 30 more days, so a real system would have to train on an older month.
- **Assumed costs.** The offer cost, its success rate and the margin are not in the data. They are assumptions, tested across scenarios.
- **Simple customer value.** It assumes constant retention and measures revenue, not profit.
- **Filtered data.** No subscription in the file ends after March 2017, so long-term retention cannot be measured well.
- **Excluded customers.** 11.2% of the February list and 2.4% of the March list did not have an active subscription ending in that month at the cutoff date.
- **Listening logs.** No recorded use may mean missing logs, not that the customer stopped listening.
- **Age and gender.** Age is missing for about 65% of customers, and gender was left out on purpose.

## Run it

The data is not included. It comes from the [KKBox Churn Prediction Challenge](https://www.kaggle.com/competitions/kkbox-churn-prediction-challenge) on Kaggle and is used here for education only.

1. Accept the competition rules and download `train`, `train_v2`, `transactions`, `transactions_v2`, `members_v3` and `user_logs` into `data/`. You need about 45 GB of free space.
2. Install the packages:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
   On a Mac, LightGBM also needs `brew install libomp`.
3. Run `notebooks/01_explore_data.ipynb`, then `notebooks/02_model.ipynb`, then `notebooks/03_listening_data.ipynb`. The last part of the second notebook refuses to run the test again while the saved results exist in `reports/`.

Notebook outputs show only totals and percentages. A check blocks any commit that contains customer data.

## Licence

The code is under the MIT licence. This project is not affiliated with KKBox or Kaggle.
