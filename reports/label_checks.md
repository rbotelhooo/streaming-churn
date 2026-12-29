# Checks of the churn labels

## What changed after these checks

Everything below this section describes an earlier version of the churn rule. The final version is in notebook 04, cell 41. The table is kept as it was, and its line numbers are used here.

| Marked "Wrong" | Corrected? | Where | What the final version does |
|---|---|---|---|
| 1. Gap of exactly 30 days | Yes | Notebook 04, cell 41 | A payment on day 30 is still in time. Only a gap of more than 30 days is churn. |
| 7. Transaction files | Yes | Notebook 04, cell 1, and notebook 05 | Both transaction files are used. The corrected March test leaves out the 85,025 customers who had already paid beyond March. |
| 8. Payments of zero | Yes | Notebook 04, cell 41 | A payment of zero is not a renewal. |
| 10a. Payment variables | Yes | Notebook 05 | The variables are calculated again from both files, without repeated rows. Later notebooks use the same corrected transactions. |

Notebooks 01 to 03 were not corrected. They are kept as the first version.

| Agreement with the official February labels | Earlier version | Final version |
|---|---|---|
| Official churners found, customers in both lists | 79.42% | **80.05%** |
| Our churners that KKBox agrees with | 98.90% | **99.40%** |
| Official churners found, full official list | 61.0% (38,731 of 63,471) | **61.5%** (39,037 of 63,471) |

The two changes to the rule were chosen after looking at the February labels, so February is not an independent test of the final rule. These values were measured before removing customers whose last payment was zero, which the project does from notebook 06 on.

## About the checks

This file compares the churn rule of this project with the KKBox documentation on Kaggle and with the official February 2017 labels (`train.csv`). March labels were not used.

- "Page" is the Kaggle data page. "Script" is `WSDMChurnLabeller.scala`.
- **Every statement about the script is not verified.** The script file was never read. The statements come from a copy of its text, pasted from the Kaggle page. In that copy, the 30-day limit is `val lateRenewals = renewals.filter(col("gap") >= 30)`.
- The page was also read as pasted text.
- "New rule" is the second version of `label_month` in notebook 04 (cell 15), not the final one (cell 41). Letters A to L are the checks that follow it.
- Cells are counted from 1. In notebooks 01 to 03, the note at the top is not counted.

| Condition | What Kaggle says | What we do | Evidence | Verdict |
|---|---|---|---|---|
| 1. Gap of exactly 30 days | Page: churn is no new subscription "within 30 days". Its only churn example has a gap of 46 days, described as "30 days away". Script (not verified): 30 days or more is churn. | 30 days or more is churn, in the old and the new rule (notebook 04, cells 2 and 15). | E: official churn is 1.2% on day 29, 8.1% on day 30 (223 customers) and 88.2% on day 31. | **Wrong** against the official labels on day 30. Agreement with the script is not verified. |
| 2. Who belongs to a month | Page: the subscription ends in the month. Its examples 2 and 3 use the end date after the month's own transactions. Script (not verified): the last transaction before the month, with dates that keep only the month before. The page says the real history starts in 2015. | The last transaction before the month, from the full history (notebook 01, cells 20 and 26; notebook 04, cell 15). | B: our definition covers 88.57% of the official list and 76.83% of its churners. "Any earlier transaction ending in the month" covers 99.06% and 98.17%. "End date after February payments" covers 7.77%. | **Different on purpose**. The official list does not follow the page examples. That it also differs from the script is not verified. |
| 3. Order on the same day | Page: nothing. Script (not verified): price, plan length and payment method joined as text, largest first; then payment before cancellation. | The same order (notebook 01, cells 18, 20 and 28; notebook 04, cell 2). We add the amount paid as a last step, which cannot change the end date. | Compared line by line with the pasted copy only. A second version in plain Python gave the same labels on invented data. | **Not verified** |
| 4. Cancellation that moves the end date earlier | Page: the end date moves back, and the gap counts from there (example 2). Script (not verified): the same, but only for cancellations before the first payment. | New rule: we use the end date of the last transaction of the month, but never a date before that transaction. | D: the date limit changes the end date of 2,731 customers and the label of 185. Only 1 of the 185 is an official churner. Agreement is 98.90% with the limit and 98.44% without. | **Confirmed** |
| 5. Pays, cancels and does not come back | Page: churn, because no new subscription follows the end date. Script (not verified): renewed, because it stops at the first payment. | New rule: churn. Old rule: renewed. | Notebook 04, cell 12: 4,248 customers, 96.0% official churn. | **Confirmed** by the page and the labels. That the script disagrees is not verified. |
| 6. What the script was used for | Page: "to generate the label for the test data set". Its dates were changed, and as written they produce February labels. | The old rule follows the pasted copy of the script. | The definition in that copy covers 86.22% of the official February list, and it calls the customers in line 5 renewed. | **Not verified** for the February labels. The results suggest that the script in the pasted copy did not create them. |
| 7. Transaction files | Page: `transactions` goes up to 28 February 2017, and `transactions_v2` up to 31 March 2017. Late rows are not explained. | Notebooks 01 to 03 use only `transactions`. Notebook 04 uses both. | J: no row in `transactions` ends after 31 March 2017. Of the 361,187 earlier rows found only in `transactions_v2`, all but 14 end after that date. K: with those rows, 1,999 of the 881,477 February customers and 85,025 of the 947,183 March customers had already paid beyond the month. | **Wrong** in notebooks 01 to 03. The first file hides early renewals. |
| 8. Valid renewal and payments of zero | Page: a "new valid service subscription", with no definition of valid. Script (not verified): any row that is not a cancellation, whatever the amount. | Any row that is not a cancellation. | F: 7,365 customers have a payment of zero from February on. Without these payments, 445 labels change to churn, and 84.3% of those are official churners. | **Wrong** against the official labels, with a small effect. Agreement with the script is not verified. |
| 9. Months with 30 full days | Page: data up to 31 March 2017. | Checks H and I use January 2016 to February 2017. | The last February end date is the 28th, and 30 days later is 30 March. For March, only end dates up to the 1st have 30 days. | **Confirmed** up to February 2017. March 2017 cannot be labelled with this data. |
| 10a. Payment variables use only the past | Page: nothing. | Transactions up to the cutoff date, from `transactions` only (notebook 01, cell 28). | No row is later than the cutoff date, but 0.80% of the February customers and 9.51% of the March customers have a missing earlier row (K). There are also 3,339 repeated rows, which count twice in the number of payments and the total paid (G). | **Wrong**: nothing comes from the future, but the history is incomplete. |
| 10b. Listening variables use only the past | Page: `user_logs` goes up to 28 February 2017. | Days up to the cutoff date (notebook 03, cell 10). | Read in the code. | **Confirmed** |
| 10c. City and signup channel use only the past | Page: `members_v3` was refreshed on 13 November 2017. | We use city and signup channel (notebook 02, cell 4). | The file has no date for these values. | **Not verified** |
| Strange values | Page: only warns about ages. | We keep them. | G: 872,339 rows have a plan of 0 days, and none is close enough to change a February label. End dates before 2015 may affect 67 customers, and end dates after 2018 may affect 17. | **Confirmed**: the effect is very small. |
| The 82,540 missing customers | Page: nothing. | They are not in our list. | C: 82,537 had a subscription ending in February and had already paid beyond it before 1 February. Their official churn is 0.53%. The table adds up to 82,537 because groups smaller than 10 customers are hidden. | **Confirmed**: they are early renewers. |

## Agreement with the official February labels

- In the 879,478 customers in both lists, the new rule finds 79.42% of the official churners. KKBox agrees with 98.90% of our churners.
- In the full official list there are 63,471 churners, and the new rule finds 38,731 of them (61.0%). Of the rest, 14,706 are outside our list and 10,034 have a different label.
- 4,632 of those 10,034 paid in February for a period ending after March. Why KKBox counts them as churners is not verified.
