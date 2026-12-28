# Reducing churn: who to contact, and with what offer

*Based on KKBox subscriptions ending in February and March 2017. Amounts are in New Taiwan dollars (NTD).*

## Recommendation

1. **Contact about 5% of customers each month**, those with the highest predicted risk of leaving. That is around 47,000 people.
2. **Keep the offer cheap.** A discount worth 10% to 25% of a monthly payment is a better bet than a free month.
3. **Test the offer before rolling it out.** Give it to half of that group, chosen at random, for one month.

Do not offer a discount to everyone. Most customers would have stayed anyway, and the discount is lost money.

## The problem

In March 2017, 8.1% of the customers whose subscription was ending did not renew within 30 days. That is about 76,000 people in one month.

They are not spread evenly:

- **Customers without auto-renew leave far more often.** In February, 30% of them left, against 2% of those with auto-renew on.
- **Customers new to the monthly renewal group leave far more often.** In March, 39% of those who were not in the February group left, against 5% of the others.

## What the model adds

A simple rule already helps: contact customers who have no auto-renew or who have just cancelled. But that group is too large, and the rule cannot say who inside it is in real danger. The model can.

If we contact 5% of customers:

| | Simple rule | Model |
|---|---|---|
| Share of leaving customers reached | 26% | 41% |
| Contacted customers who were really leaving | 43% | 66% |

## Does it pay?

We compared five ways of choosing customers, under these assumptions: the offer costs 25% of a monthly payment, it convinces 20% of the customers who were about to leave, and the margin is 50%.

| Who gets the offer (March) | Customers | Estimated profit |
|---|---|---|
| Everyone | 947,183 | −19,980,000 |
| Simple rule | 113,826 | 1,430,000 |
| 5% with the highest risk | 47,359 | 2,650,000 |
| 5% with the most value at risk | 47,359 | 3,010,000 |
| Only customers where it is expected to pay | 40,560 | 3,010,000 |

**These are estimates, not forecasts.** The three assumptions do not come from the data. When we changed the cost and the success rate across 16 combinations, on February data:

- offering it to everyone lost money in all 16;
- choosing only customers where it is expected to pay never lost money;
- a free month paid off for very few customers, about 1% of them if it convinced 20%.

**Break-even:** for the 5% with the highest risk, the offer pays for itself if it convinces at least 3.8% of the customers who were about to leave.

## What we do not know yet

**We do not know if the offer works.** The model says who is likely to leave, not who would stay because of a discount. Only an experiment can answer that.

**Proposed experiment**

- **Who:** the 5% with the highest risk, about 47,000 customers.
- **How:** half receive the offer and half do not, chosen at random.
- **What we measure:** the share who renew within 30 days. We also check profit, and whether the customers who stayed are still there three months later.
- **Size:** about 9,000 customers per group are enough to detect a drop of 2 points in churn. We would have more than 23,000 per group, so one month is enough.
- **Decision:** the offer has to reduce churn by at least 2.5 points to pay for itself. Below that, we stop or try a cheaper one.

## Risks

- **The model underestimated churn in March:** it predicted 5.6% and the real figure was 8.1%. It still chose the right customers better than the rule, but its probabilities must be updated every month.
- **We tested a single month.** Results may differ in other months.
- **Customer value is approximate.** It assumes that retention stays constant, and it does not include the cost of music rights or support.
- **Some customers pay without using the service.** In February, 180,212 customers with auto-renew had no recorded use in 60 days, and only 3.2% of them left. Contacting them could remind them to cancel, so any message should be tested first.

## Next steps

1. Run the experiment for one month.
2. Do not build a listening data pipeline only for this. It reached less than 1 extra point of churners in March.
3. Look at why customers new to the renewal group leave so often. They are 9% of customers and 43% of the losses.
