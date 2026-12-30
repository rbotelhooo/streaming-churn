# Which subscribers are we losing, and who should we act on first?

I studied churn in a music streaming service, with real data from KKBox. I built a model that says who is likely to leave, wrote down what it had to achieve, and tested it on three months that were not used to train it.

## The answer

- **The model finds more churners than a simple rule.** Over three test months, contacting the 5% of customers with the highest risk reached 38% of the churners. With the same number of contacts, logistic regression, a simpler model, reached 35%, and a simple rule reached 24%. A stronger simple rule, with plan length and payment method, reached 28%. LightGBM's advantage over logistic regression comes from customers with only one payment: it reached 91% of their churners, and logistic regression 61%.
- **It works mostly for customers without automatic renewal.** It reached 63% of the churners in this group, but only 12% of the churners with automatic renewal, who are almost half of all churners. For those with automatic renewal who were also in the list of the month before, 42% of all churners, it reached 4%, the same as the simple rule.
- **The test still failed.** I had set three conditions and the model missed one. In December it predicted 32% less churn than there really was. The simple rule and logistic regression would have missed this condition too, by 28% and 29%. December had 6.0% churn, and the months used for training had 4.3% to 4.6%. With a limit of 45 or 60 days instead of 30, the December prediction would be within 3% of real churn. I chose 30 days before the test, so the result does not change.
- **A large part of the December churn looks like a payment problem.** On 5 December, 19,211 customers with the same payment method were due to renew, and 82% of them churned. On other days it was 1% to 2%. Of all December churners with that method, 70% paid again within 60 days. Only 33% of them had cancelled, against 98% in November. I could not check if they kept listening to music, because the listening file was not available. I do not know the cause.
- **I cannot show that an offer pays.** It depends on how many customers it convinces and how long they stay, and the data does not say. I recommend a small experiment before any campaign.

Most churn comes from two groups that overlap: customers without automatic renewal (12% of customers, 52% of churners) and customers who were not in the list of the month before (10% of customers, 44% of churners).

![Left: churners found at 5% by the simple rule, logistic regression and LightGBM. Right: churn predicted by LightGBM and actual churn. December 2016 to February 2017.](reports/final_results.png)

The report for a manager is in [reports/report.md](reports/report.md).

## What I got wrong first

My first version tested the model on March 2017 only. It had two mistakes, and I made a third one while correcting it. The full record is in [reports/decisions.md](reports/decisions.md).

- **Wrong customers.** 85,025 customers in the March test had already paid beyond March. One transaction file leaves out payments that end after 31 March, so I now use both files.
- **Training on a result I could not know.** I trained on February to predict March, but on 1 March nobody knows yet who left in February.
- **A limit that was too easy.** When I built my own churn labels, 98.8% matched the official ones, above the 98% limit I had set. But they missed 27% of the churners. I rejected that rule and wrote a better one.

## How it works

- **Data:** two transaction files, with 21.5 million and 1.4 million rows, and a customer file. SQL in DuckDB turns them into one row per customer and month.
- **Customers:** those whose subscription, as known on the first day of the month, ends in that month. Their last payment must be above zero. There were 852,684 to 875,500 in each test month. This rule leaves out 1.4% of customers in the test months, but 18% of the churners. In November 2016 it leaves out 60% of the churners. So the results are only about paying customers.
- **Churn:** the customer has no access at the end of the month and does not pay within 30 days after access ended.
- **Model:** LightGBM, with 15 features from payments and the customer profile. I compared it with logistic regression and with a simple rule: the churn rate by automatic renewal and last cancellation.
- **Choosing the settings:** only on September, October and November 2016.
- **Final test:** December 2016, January 2017 and February 2017. For each month, I trained only on earlier months whose churn was already known on its first day. I published the conditions before I ran the test, and [the commit history](https://github.com/rbotelhooo/streaming-churn/commit/fad480b4e643e78bb06cbc2ad47c4bb5aa81bed4) shows it. No model had been tested on December or January before, but I had already seen their churn rates. I had already used February in my first version.

| Condition, set before the test | December | January | February | Result |
|---|---|---|---|---|
| LightGBM finds more churners at 5% than logistic regression and the simple rule | 29.8 / 28.5 / 19.5% | 45.0 / 41.2 / 26.3% | 41.7 / 37.7 / 27.4% | Pass |
| Predicted churn is within 20% of actual churn | -32.2% | -5.1% | -6.9% | **Fail** |
| The contact rule makes a profit over the three months, if a saved customer stays 3 months (NTD) | 40,820 | 131,063 | 20,539 | Pass (192,423) |

The contact rule is a different, much smaller group than the 5%. It offers something only to customers with a positive expected profit: 0.41% of customers and 6% of churners. With my assumptions, a positive expected profit is the same as a risk above 50%, whatever the price. So the third condition mostly shows that more than half of the chosen customers really left (74%). It does not prove that the offer pays.

In December, the probabilities of LightGBM were also worse than those of the simple rule (log loss 0.219 against 0.214, lower is better).

**After the test,** I looked for the causes. In a separate check on March 2017, LightGBM found only 19.4% of churners and logistic regression found 39.2%. Without December in the training data, LightGBM found 41.5%. Without the two features based on days, and with December, it found 41.3%. One day is enough to explain it: without the 19,211 customers due on 5 December, 0.4% of the training data, it found 40.8%. Without the customers due on 6 December, it found 18.9%. This is an explanation, not a new test, and the test result stays the same.

**I tried to improve the model and did not.** A smaller version passed my rules, but over the three months it found fewer churners (36.9% against 38.1%). Separate models for automatic and manual renewal found only 0.7 points more, below the 1 point I had set. I keep the model of the test.

## Limits

- **The offer is an assumption.** Its cost (25% of a monthly payment), its success (20% of churners) and the margin (50%) are not in the data. Neither is how long a saved customer stays.
- **My labels are not the KKBox labels.** Among customers in both lists, my rule finds 80% of the official churners. Counting the customers that only KKBox includes, it finds 61.5%. I measured both before removing customers whose last payment was zero.
- **The predicted risk is reliable only for customers without automatic renewal.** I split each type of customer into five risk groups in each month. Without automatic renewal, all 15 predictions were within 20% of real churn. With automatic renewal, 11 of 15 were not.
- **Two features cannot be checked.** City and signup channel come from a file updated in November 2017. I cannot check that they had the same values on the prediction date. From September to November, the model was slightly better without them, so a next version should leave them out.
- **The model is not ready for use.** One unusual day in the training data was enough to damage its March result. A simple check marked that day and no other. With it, the smaller version found 40.9% of churners in March instead of 17.7%. But I wrote the check after seeing the day, so it needs a test on new months.
- **The data is old.** It ends in March 2017.

## Notebooks

Notebooks 01 to 03 are the first version. Their results were later corrected.

| Notebook | What it does |
|---|---|
| [01_explore_data](notebooks/01_explore_data.ipynb) | First version: checks the files and builds the customer table |
| [02_model](notebooks/02_model.ipynb) | First version: first model and first March test |
| [03_listening_data](notebooks/03_listening_data.ipynb) | First version: tests if listening data helps |
| [04_more_months](notebooks/04_more_months.ipynb) | Builds churn labels for more months and compares them with KKBox ([summary](reports/label_checks.md)) |
| [05_corrected_march](notebooks/05_corrected_march.ipynb) | Corrects the customers in the March test |
| [06_paying_customers](notebooks/06_paying_customers.ipynb) | Removes customers whose last payment was zero |
| [07_choose_model](notebooks/07_choose_model.ipynb) | Chooses the settings and the contact rule |
| [08_final_test](notebooks/08_final_test.ipynb) | Runs the final test |
| [09_why_december_and_march](notebooks/09_why_december_and_march.ipynb) | Looks for the causes of the December and March results |
| [10_where_it_fails](notebooks/10_where_it_fails.ipynb) | Looks at which churners the model misses and how big the experiment must be |
| [11_december_day_and_limit](notebooks/11_december_day_and_limit.ipynb) | Tests if 5 December explains the March result, and what changes with a limit of 45 or 60 days |
| [12_better_model](notebooks/12_better_model.ipynb) | Tries simpler and separate models, a stronger simple rule and a check for unusual days |

## Run it

The data is not included, because the competition rules do not allow sharing it. I use it for education only.

1. Accept the rules of the [KKBox Churn Prediction Challenge](https://www.kaggle.com/competitions/kkbox-churn-prediction-challenge) on Kaggle. Download these files and extract them into `data/`: `train.csv`, `train_v2.csv`, `transactions.csv`, `transactions_v2.csv` and `members_v3.csv`. Notebook 03 and one check in notebook 09 also need `user_logs.csv`, which is very large. With it, you need about 45 GB of free space.
2. Install the packages:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
   On a Mac, LightGBM also needs `brew install libomp`.
3. Run the notebooks in order. The tests in notebooks 02 and 08 stop on purpose if their results are already saved. To repeat them in your own copy, first remove `reports/test_metrics.csv` and `reports/final_conditions.csv`.
4. To draw the chart again, run `python scripts/plot_final_results.py`. It reads only totals.
5. To test the shared code with invented customers, run `python -m unittest discover tests`.

Notebook outputs show only totals. To turn on the check that blocks commits with customer data, run `git config core.hooksPath .githooks`.

## Licence

The code is under the MIT licence. This project is not affiliated with KKBox or Kaggle.
