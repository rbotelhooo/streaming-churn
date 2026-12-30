# Reducing churn: what to do next

*Based on KKBox subscriptions ending in December 2016, January 2017 and February 2017. Amounts are in New Taiwan dollars (NTD). A "churner" is a customer who lost access and did not pay again within 30 days.*

## What I recommend

1. **Ask the payments team what happened on 5 December 2016.** On that day, 15,634 churners with the same payment method lost access. Most churners with this method paid again later, so this may be a payment problem and not customers who wanted to leave.
2. **Run a small experiment on the 5% of customers with the highest risk.** Give the offer to about 5,300 customers and compare them with about 5,300 who do not get it, chosen at random. The comparison is fair even if the model is not perfect, because both groups come from the same list. If the offer convinces nobody, the expected cost is up to about 130,000 NTD. Follow both groups for at least three months. Compare the churn of the two groups. Also record the money received, but do not decide with it: payments vary so much that the experiment would need 21,500 to 172,600 customers in each group.
3. **Do not launch a wide discount campaign now.** Most customers would stay anyway, and the discount given to them is lost.

## Why

**Two groups leave the most.** They overlap.

- Customers without automatic renewal are 12% of customers and 52% of churners.
- Customers who were not in the list of the month before are 10% of customers and 44% of churners.

**The model helps to find them.** If we contact 5% of customers each month, about 43,000 people, the model reaches 38% of the churners. A simple rule, based on automatic renewal and cancellations, reaches 24%. A stronger rule, with plan length and payment method, reaches 28%. A simpler model, logistic regression, reaches 35%. Of the customers the model picks, 38% really leave. The other 62% would have stayed.

The model works mostly for customers without automatic renewal: it reaches 63% of their churners, but only 12% of the churners with automatic renewal. It finds almost none of the churners with automatic renewal who were already in the list of the month before (4%), and they are 42% of all churners.

**The model failed its test.** I set three conditions before the test and it missed one. In December it expected 4.1% of customers to leave, and 6.0% did. The other two months were close.

**December looks like a payment problem.** With this payment method and automatic renewal, 15,634 of the customers who lost access on 5 December count as churners. On other days in December there were 158 to 453. Of the customers with this method who were due to renew on 5 December, 82% churned. On other days it was 1% to 2%. Of all December churners with this method, 70% paid again within 60 days. In November it was 8%. Only 33% of them had cancelled, against 98% in November. About 16,200 of them paid 31 to 45 days after losing access, just after my 30-day limit. With a limit of 45 days, December churn would be 3.7%, and the model would expect 3.8%. I could not check if they kept listening to music. I do not know the cause.

## Does an offer pay?

I assumed that the offer costs 25% of a monthly payment, convinces 20% of the churners, and that the margin is 50%. I also assumed that churners who refuse the offer cost nothing, because they do not use the discount. The answer then depends on how long a saved customer stays. There are two different ways to choose who gets it. The small group, on the right, was chosen assuming that a saved customer stays 3 months. With my assumptions, it is simply the customers with a risk above 50%.

| | The 5% with the highest risk | Only customers with a positive expected profit |
|---|---|---|
| Customers contacted in three months | 129,552 (5%) | 10,732 (0.41%) |
| Churners reached | 38% | 6% |
| Profit if they stay 1 month | -2,590,939 | -43,691 |
| Profit if they stay 2 months | -1,851,538 | 74,366 |
| Profit if they stay 3 months | -1,112,136 | 192,423 |
| Profit with the 12-month value | 2,037,537 | 748,100 |

- **The 5% group** reaches many churners, but it loses money if saved customers stay only 1 to 3 months.
- **The small group** loses less and starts to pay earlier, but it leaves out about 94% of the churners.

The 12-month value is an estimate of what a customer pays in a year, counting the chance that they leave before the end.

These are estimates, not forecasts.

## What the experiment would tell us

- **It would tell us** if the offer reduces churn in the 5% group. With 5,300 customers in each group, it has an 80% chance of detecting a drop of about 2.6 points.
- **It would help to tell us if the offer pays.** With the 12-month value, churn must drop by 4.4 to 4.6 points. If the offer convinces 20% of churners, the drop would be 7 to 9 points. Groups of 1,500 are too small to separate these two numbers well.
- **If saved customers stay only 3 months,** churn must drop by 11 to 13 points. That is more than the 7 to 9 I assume, so the offer would lose money.
- **It would tell us if the effect lasts,** but only if we follow both groups for at least three months.
- **It would not tell us** if the offer works in the small group, because few of its customers would be in the experiment.

**How to read the result:** if saved customers stay 3 months, the offer must convince 26% to 36% of the churners to pay for itself. With the 12-month value, 10% to 13% is enough. If they stay only 1 month, it never pays.

## What could be wrong

- **The assumptions.** The cost, the success of the offer and the margin are my assumptions. They are not in the data.
- **Unusual months.** After the test, I checked March 2017. The model found only 19% of the churners, and a simpler model found 39%. It found 41% without the customers due on 5 December, who are 0.4% of its training data. This is an explanation, not a new test. A simple check would have found that day, but I wrote it after seeing the problem. The model needs a test on new months before it is used.
- **Customers left out.** Customers whose last payment was zero are not in these results. In the three months, they were 18% of all churners.
- **My definition of churn.** It is close to the KKBox definition, but not the same. Some customers who paid late count as churners.
- **Old data.** It ends in March 2017. Customers and prices may have changed since then.

The full record of my decisions and mistakes is in [decisions.md](decisions.md).
