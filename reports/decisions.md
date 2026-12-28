# Decisions made before opening the March test set

- Population: active subscriptions that end in the following month.
- Features: only transactions up to the cutoff date. Age and gender are not used.
- Model: LightGBM, 300 trees, learning rate 0.05, 63 leaves, trained on all February customers.
- Baseline: churn rate by auto-renew status and cancellation of the last transaction.
- Main metric: share of churners reached when contacting the 5% with the highest risk.
- Base scenario: the offer costs 25% of a monthly payment, convinces 20% of churners, margin is 50%. These three values are assumptions.
- The test runs once. Nothing changes after seeing it.
