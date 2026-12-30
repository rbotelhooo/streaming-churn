# Decisions

## 1. Before the first March test

Kept as I wrote it. Sections 2 and 3 explain what was wrong.

- Population: active subscriptions that end in the following month.
- Features: only transactions up to the cutoff date. Age and gender are not used.
- Model: LightGBM, 300 trees, learning rate 0.05, 63 leaves, trained on all February customers.
- Baseline: churn rate by auto-renew status and cancellation of the last transaction.
- Main metric: share of churners reached when contacting the 5% with the highest risk.
- Base scenario: the offer costs 25% of a monthly payment, convinces 20% of churners, margin is 50%. These three values are assumptions.
- The test runs once. Nothing changes after seeing it.

## 2. What I found wrong (28 December 2026)

I took most of these decisions on 28 December and wrote them down on 29 December.

- **The March test had the wrong customers.** 85,025 of them had already paid beyond March. One transaction file leaves out payments that end after 31 March. I now use both files and report both results. This means I used March again after seeing it, so the corrected result is not a clean test.
- **Removing them is right.** KKBox labels 16% of them as churn, but 99.1% of those still had access after 31 March. I do not know why KKBox counts them.
- **The training was not realistic.** I trained on February to predict March, but on 1 March nobody knows yet who left in February.
- **A sentence in the report is no longer true.** The report says that contacting only customers where it is expected to pay never lost money. That was true with the first numbers. After the correction it loses a small amount in 1 of the 16 cost scenarios.
- **The recommendation did not follow the report's own numbers.** The report values a saved customer over 12 months. With that value, contacting by value at risk made more profit than contacting by highest risk, which is what I recommended.

## 3. How I define churn (28 December 2026)

I needed labels for more months, so I built my own and compared them with the official ones for February.

- **First try, rejected.** 98.8% of labels matched, above the 98% limit I had set. The limit was wrong: with 4.5% churn, high agreement hides missed churners. I missed 27% of them.
- **A suspicion I dropped.** I thought the official labels were wrong because some February payments are only in the second file. KKBox had labelled 71% of those customers as renewed, so this was not the main cause.
- **What my first rule missed.** Customers who paid, cancelled and never came back counted as renewed. KKBox labels 96% of them as churn, and I agree.

**Final rule:** a customer whose subscription ends in a month has churned if they have no access at the end of that month and do not pay within 30 days after it ended.

- Day 30 is still in time. The KKBox page says "within 30 days", and only 8% of customers who paid on day 30 are official churners.
- A payment of zero is not a renewal. 84% of the labels this changes are official churners.
- If a cancellation gives an end date before the cancellation itself, I use the day of the cancellation.

**Who is in the list:** customers whose subscription, as known on the first day of the month, ends in that month.

- Customers who already renewed are out. They have no decision to make in that month.
- Customers whose last payment was zero are out in every month. I decided this before seeing the effect on the model. I had already seen that one group of them, payment method 35, had churn of up to 96% in some months.

**How close it is to KKBox:** among customers in both lists, my rule finds 80% of the official churners, and KKBox agrees with 99% of the churners I find. My list leaves out some customers that KKBox includes. Counting them, I find 61.5% of all official churners. I measured these three values before removing customers whose last payment was zero, so the last one is a little lower for the final list.

**Months:** July 2016 to February 2017. I start in July because payment method 39 had an unexplained jump in churn between March and June 2016.

## 4. Choosing the model (29 December 2026)

I compared options on September, October and November 2016 only.

- **Training months:** only months whose churn was already known on the prediction date. That means 30 days after the last subscription in the month ended.
- **More months help very little:** the average log loss is 0.15% better in October and November. September had only one month to train on. I use all months because that was the rule I set before.
- **Model:** LightGBM with 15 leaves, at least 100 customers per leaf, 200 trees and a learning rate of 0.05. It is the simplest option within 1% of the best average log loss. The gain over the first settings is small, 0.7%.
- **Comparison model:** logistic regression with C = 0.01. LightGBM found 3.1 to 3.7 points more churners in all three months.
- **Features:** the same as in the first version. No listening data.
- **Same result every time:** duplicates removed, fixed row order and fixed seeds. When customers have the same score in the simple rule, I use the average.

**Who to contact:** only customers with a positive expected profit, assuming a saved customer stays 3 more months. I chose the option with the highest total profit in that case.

| If a saved customer stays | Top 5% by risk | Top 5% by value at risk | Only positive expected profit |
|---|---|---|---|
| 3 months, total of the three months (NTD) | -1,298,541 | -1,402,538 | +97,985 |

This rule contacts far fewer than 5% of customers, so it also reaches far fewer churners. I report the two results separately.

## 5. Final test, decided before running it (29 December 2026)

| Test month | Trained on |
|---|---|
| December 2016 | July to October 2016 |
| January 2017 | July to November 2016 |
| February 2017 | July to December 2016 |

The test is run once. I do not change the model or the rules after seeing it.

**The test passes if all three are true:**

1. In each of the three months, LightGBM finds more churners in the top 5% than both the simple rule and logistic regression.
2. In each of the three months, the average predicted churn is within 20% of the real churn. For example, if real churn is 5%, the prediction must be between 4% and 6%.
3. The total profit of the contact rule over the three months is above zero, if a saved customer stays 3 months.

**What I expect:** December will be the weakest month, because churn among customers with automatic renewal was about twice the usual level.

**What I had already seen:** the churn rates of all test months, and earlier model results for February and March. No model had been tested on December or January.

**March 2017** is reported separately and does not count for the decision. It uses the official KKBox labels, which follow a different definition, and the model is trained on July to December 2016.

## 6. What this data cannot answer

- Whether the offer convinces anyone. The 20% is an assumption.
- How long a saved customer stays. The profit changes a lot with this and with the share of customers the offer convinces.

Only an experiment with a control group can answer these two questions.

## 7. Result of the final test (29 December 2026)

**The test failed.** Two of the three conditions passed, and I needed all three.

| Condition | December | January | February | Result |
|---|---|---|---|---|
| 1. LightGBM finds more churners in the top 5% (LightGBM / logistic / rule) | 29.8 / 28.5 / 19.5% | 45.0 / 41.2 / 26.3% | 41.7 / 37.7 / 27.4% | Pass |
| 2. Predicted churn within 20% of real churn | -32.2% | -5.1% | -6.9% | **Fail** |
| 3. Total profit of the contact rule, 3-month case (NTD) | 40,820 | 131,063 | 20,539 | Pass (192,423) |

- December was the weakest month, as I expected. The model did not see the extra churn among customers with automatic renewal.
- The contact rule reaches only 6.1% of churners and loses money if a saved customer stays 1 month.
- In March, which does not count for the decision, LightGBM found only 19.4% of churners. Logistic regression found 39.2% and the simple rule 28.3%. I do not know why yet.

I do not change the model because of this result. Next I look for the cause of December and March. Anything I learn there is an explanation, not a new test result.

## 8. Why December and March went wrong (29 December 2026)

These checks were made after the test. They explain the result and do not change it.

- **December looks like a payment problem.** 15,634 customers with automatic renewal and payment method 41 lost access on 5 December and count as churn. On other days there were 158 to 453. In the whole month, 70% of the churners with this method paid again within 60 days. In November it was 8%. I do not know what happened on that day.
- **March failed mainly because December was in the training data.** Without December, LightGBM finds 41.5% of churners in March instead of 19.4%. Without the two features based on days, it finds 41.3%.
- **Logistic regression was more stable, but not better in most months.** LightGBM found more churners in 6 of 7 months. The worst month was 19.4% for LightGBM and 28.5% for logistic regression.

**What I decide:** I do not change the model or the test result. For a next version, I would check each month for unusual days before training on it, replace the features based on days, and test on months I have not seen.

## 9. Next checks, decided before running them (29 December 2026)

A review found weak points in my analysis. These checks look at them. I have already seen the results of December to March, so **this is exploration, not a new test**. The result of the final test does not change.

**Notebook 10: where does the model fail?** No new model.

- I split the customers who were not in the list of the month before into three: first payment, plan longer than 31 days, and all others.
- A group is badly predicted if the average prediction is more than 20% away from its real churn.
- I calculate the size of the experiment for churn and for money received.

**Notebook 11: is 5 December the cause of the March result?** I train again without the customers with payment method 41 and automatic renewal whose subscription ended on 5 December.

- The cause is supported if LightGBM finds at least 36.2% of churners in March and at least 40.75% in February. These are the limits of notebook 09.
- As a control, I do the same for 6 December. If that also solves March, the day is not the cause.
- I also show the result without only the 15,634 churners. It does not count for the decision, because it removes customers by their result.

**Notebook 11: does the 30-day limit matter?** I compare 30, 45 and 60 days.

| Limit | Months I can measure |
|---|---|
| 30 days | December, January, February |
| 45 days | December, January |
| 60 days | December |

- In each comparison, all limits use the same training months, and only months whose churn was already known.
- The December failure depends on the limit if the prediction is within 20% of real churn with both 45 and 60 days.
- The official rule stays at 30 days, whatever the result.

**Notebook 12: can the model be better?** I choose with September, October and November 2016 only, and change one thing at a time.

- **Simpler or safer changes** stay if the average log loss is not more than 1% worse: no city and signup channel, days as customer limited to 365, and smaller settings.
- **A separate model for automatic renewal** stays only if it finds at least 1 point more churners at 5% on average, and the log loss is not worse.
- **A stronger simple rule** is added for comparison: churn rate by automatic renewal, plan length and payment method.
- Then I show the final version once for December to March, even if it is worse.

## 10. What notebooks 10 and 11 showed (29 December 2026)

- **Where the model fails:** it finds 63% of churners with manual renewal and 12% with automatic renewal. Its advantage over logistic regression comes from customers with only one payment.
- **Experiment:** 5,300 customers in each group are enough to measure churn, but not money received. I had recommended comparing money, and I corrected the report.
- **5 December explains the March result.** Without the customers due on that day, LightGBM finds 40.8% of churners in March. Without 6 December, it finds 18.9%.
- **The December failure depends on the limit.** With 45 and 60 days, the prediction is within 3% of real churn. The official limit stays at 30 days and the test stays failed.

**One more rule for notebook 12, decided before running it.** I also show the final version without unusual days in the training data. A day is unusual if at least 1,000 customers with the same payment method and type of renewal were due, and their churn was at least 5 times the median of the other days of that month. I chose this rule after seeing 5 December, so it only shows what such a check could do. It does not choose the model.

## 11. What notebook 12 showed (30 December 2026)

- **Simpler changes:** all four passed my rule, but together they found 40.6% of churners from September to November instead of 42.4%. The rule looked only at log loss, so it did not protect what matters most. Leaving out only city and signup channel improved both.
- **Separate models:** 0.7 points more, below the 1 point I had set. They do not stay.
- **Stronger simple rule:** 28% over the three test months, against 24% for the simple rule and 38% for LightGBM.
- **Unusual days:** the check marked only 5 December.

**What I decide:** the model of notebook 08 stays as the official one, and its test stays failed. For a next version, I would leave out city and signup channel, check for unusual days, judge changes by churners found and not only by log loss, and test on months I have not seen.
