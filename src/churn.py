"""Shared code for notebooks 10 to 12: churn rule, features, models and measures.

The rule and the features are the ones of notebook 08. The only new option is `limit`,
the number of days without paying after which a customer counts as a churner.
"""
import numpy as np
import pandas as pd
from lightgbm import LGBMClassifier
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, log_loss
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

SEED = 42
THREADS = 4
LIMIT = 30

CATEGORICAL = ["payment_method", "city", "signup_channel"]
NUMERIC = ["days_since_last", "days_until_expiry", "days_as_customer", "n_payments", "n_cancellations", "total_paid",
           "n_plan_lengths", "plan_days", "list_price", "amount_paid", "auto_renew", "last_was_cancellation"]
FEATURES = NUMERIC + CATEGORICAL

# Order of transactions on the same day. The last one decides when access ends.
SAME_DAY = """paid_on, plan_key DESC, is_cancel,
              CASE WHEN is_cancel = 1 THEN expires_on END DESC,
              CASE WHEN is_cancel = 0 THEN expires_on END, actual_amount_paid,
              is_auto_renew, payment_method_id DESC, payment_plan_days DESC, plan_list_price DESC"""


# ---------- Dates ----------

def first_day(month):
    return pd.Period(month, "M").start_time.normalize()


def churn_known_on(month, limit=LIMIT):
    """Day when the churn of every customer of the month is known."""
    return pd.Period(month, "M").end_time.normalize() + pd.Timedelta(days=limit)


def allowed_months(month, months, limit=LIMIT):
    """Months whose churn is already known on the first day of `month`."""
    return [m for m in months if churn_known_on(m, limit) < first_day(month)]


# ---------- Customers, churn and features ----------

def use_transactions(con, rows, before=None):
    """Read all transactions of the file `rows`, or only those paid before a date."""
    rule = "TRUE" if before is None else f"transaction_date < DATE '{before}'"
    con.execute(f"""
        CREATE OR REPLACE VIEW tx_all AS
        SELECT msno, payment_method_id, payment_plan_days, plan_list_price, actual_amount_paid, is_auto_renew, is_cancel,
               transaction_date AS paid_on, membership_expire_date AS expires_on,
               CAST(plan_list_price AS VARCHAR) || CAST(payment_plan_days AS VARCHAR)
                 || CAST(payment_method_id AS VARCHAR) AS plan_key
        FROM '{rows}' WHERE {rule}
    """)


def label_month(con, month, limit=LIMIT):
    """Make the table `labels`: one row for each customer whose subscription ends in the month."""
    start = f"DATE '{month}-01'"
    con.execute(f"""
        CREATE OR REPLACE TABLE labels AS
        WITH before_month AS (
            SELECT msno, expires_on, is_auto_renew, payment_method_id, payment_plan_days, actual_amount_paid,
                   ROW_NUMBER() OVER (PARTITION BY msno ORDER BY {SAME_DAY}) AS position,
                   COUNT(*) OVER (PARTITION BY msno) AS total
            FROM tx_all WHERE paid_on < {start}
        ),
        due AS (
            SELECT msno, expires_on AS last_expiry, is_auto_renew, payment_method_id, payment_plan_days,
                   actual_amount_paid, total AS transactions_before
            FROM before_month
            WHERE position = total AND expires_on >= {start} AND expires_on < {start} + INTERVAL 1 MONTH
        ),
        in_month AS (
            SELECT msno, GREATEST(expires_on, paid_on) AS ends_on,
                   ROW_NUMBER() OVER (PARTITION BY msno ORDER BY {SAME_DAY}) AS position,
                   COUNT(*) OVER (PARTITION BY msno) AS total
            FROM tx_all
            WHERE paid_on >= {start} AND paid_on < {start} + INTERVAL 1 MONTH
              AND NOT (is_cancel = 0 AND actual_amount_paid = 0)
        ),
        next_payment AS (
            SELECT msno, MIN(paid_on) AS next_paid_on
            FROM tx_all
            WHERE is_cancel = 0 AND actual_amount_paid <> 0 AND paid_on >= {start} + INTERVAL 1 MONTH
            GROUP BY msno
        ),
        month_end AS (
            SELECT d.*, COALESCE(m.ends_on, d.last_expiry) AS ends_on, n.next_paid_on
            FROM due d
            LEFT JOIN in_month m ON m.msno = d.msno AND m.position = m.total
            LEFT JOIN next_payment n ON n.msno = d.msno
        )
        SELECT *,
               CASE WHEN ends_on >= {start} + INTERVAL 1 MONTH THEN 0
                    WHEN next_paid_on IS NULL THEN 1
                    WHEN date_diff('day', ends_on, next_paid_on) > {int(limit)} THEN 1
                    ELSE 0 END AS is_churn
        FROM month_end
    """)


def build_features(con, month, members):
    """Make the table `features`, using only transactions paid before the month."""
    start = f"DATE '{month}-01'"
    con.execute(f"""
        CREATE OR REPLACE TABLE features AS
        WITH before_month AS (
            SELECT *, ROW_NUMBER() OVER (PARTITION BY msno ORDER BY {SAME_DAY}) AS position,
                   COUNT(*) OVER (PARTITION BY msno) AS total
            FROM tx_all WHERE paid_on < {start}
        ),
        due AS (
            SELECT * FROM before_month
            WHERE position = total AND expires_on >= {start} AND expires_on < {start} + INTERVAL 1 MONTH
        ),
        payment_history AS (
            SELECT b.msno,
                   COUNT(*) FILTER (WHERE b.is_cancel = 0) AS n_payments,
                   COUNT(*) FILTER (WHERE b.is_cancel = 1) AS n_cancellations,
                   COALESCE(SUM(b.actual_amount_paid) FILTER (WHERE b.is_cancel = 0), 0)::BIGINT AS total_paid,
                   COUNT(DISTINCT b.payment_plan_days) AS n_plan_lengths,
                   MIN(b.paid_on) AS first_paid_on,
                   ARG_MAX(b.actual_amount_paid, b.position) FILTER (WHERE b.is_cancel = 0) AS last_paid
            FROM before_month b JOIN due d ON d.msno = b.msno
            GROUP BY b.msno
        )
        SELECT d.msno, h.last_paid,
               date_diff('day', d.paid_on, {start} - 1) AS days_since_last,
               date_diff('day', {start} - 1, d.expires_on) AS days_until_expiry,
               date_diff('day', h.first_paid_on, {start} - 1) AS days_as_customer,
               h.n_payments, h.n_cancellations, h.total_paid, h.n_plan_lengths,
               d.payment_plan_days AS plan_days,
               d.plan_list_price AS list_price,
               d.actual_amount_paid AS amount_paid,
               d.is_auto_renew AS auto_renew,
               d.is_cancel AS last_was_cancellation,
               d.payment_method_id AS payment_method,
               m.city AS city,
               m.registered_via AS signup_channel
        FROM due d
        JOIN payment_history h ON h.msno = d.msno
        LEFT JOIN '{members}' m ON m.msno = d.msno
    """)


# ---------- Models ----------

def join_months(data, month, training):
    """Training and test tables. The categories come from the training months only."""
    train = pd.concat([data[m] for m in training], ignore_index=True)
    test = data[month].copy()
    for c in CATEGORICAL:
        train[c] = train[c].astype("category")
        test[c] = pd.Categorical(test[c], categories=train[c].cat.categories)
    return train, test


def fit_lightgbm(train, features=FEATURES, leaves=15, min_child=100, trees=200):
    model = LGBMClassifier(n_estimators=trees, learning_rate=0.05, num_leaves=leaves, min_child_samples=min_child,
                           random_state=SEED, verbose=-1, deterministic=True, force_row_wise=True, n_jobs=THREADS)
    return model.fit(train[features], train["is_churn"])


def fit_logistic(train, features=FEATURES, c=0.01):
    numeric = [f for f in features if f not in CATEGORICAL]
    categorical = [f for f in features if f in CATEGORICAL]
    model = make_pipeline(
        ColumnTransformer([
            ("num", StandardScaler(), numeric),
            ("cat", OneHotEncoder(handle_unknown="ignore", min_frequency=500), categorical),
        ]),
        LogisticRegression(max_iter=1000, C=c),
    )
    return model.fit(train[features], train["is_churn"])


def predict_rule(train, test, groups=("auto_renew", "last_was_cancellation")):
    """Churn rate of each group in the training months."""
    groups = list(groups)
    rates = train.groupby(groups, observed=True)["is_churn"].mean().rename("prob").reset_index()
    return test[groups].merge(rates, on=groups, how="left")["prob"].fillna(train["is_churn"].mean()).to_numpy()


# ---------- Measures ----------

def select_top(prob, pct=5):
    """The customers with the highest risk. Ties follow the order of the rows."""
    selected = np.zeros(len(prob), dtype=bool)
    selected[np.argsort(-prob, kind="stable")[:int(len(prob) * pct / 100)]] = True
    return selected


def share_ties(prob, pct=5):
    """1 for customers above the limit, and an equal share of the remaining places for those tied at the limit."""
    n = int(len(prob) * pct / 100)
    limit = np.sort(prob)[::-1][n - 1]
    selected = (prob > limit).astype(float)
    tied = prob == limit
    selected[tied] = (n - selected.sum()) / tied.sum()
    return selected


def measure(y, prob, ties=False):
    """Use ties=True for a simple rule, where many customers have the same score."""
    y = np.asarray(y)
    top = share_ties(prob) if ties else select_top(prob).astype(float)
    return {"actual_churn_pct": 100 * y.mean(), "predicted_churn_pct": 100 * prob.mean(),
            "reached_5pct": 100 * (y * top).sum() / y.sum(), "precision_5pct": 100 * (y * top).sum() / top.sum(),
            "log_loss": log_loss(y, prob), "pr_auc": average_precision_score(y, prob)}
