"""User-level funnel, randomized experiment and calendar-month retention."""
import numpy as np
import pandas as pd
from statsmodels.stats.proportion import proportions_ztest, confint_proportions_2indep

STAGES = ["view", "cart", "checkout", "purchase"]

def validate(users):
    if users.empty or users.user_id.isna().any() or users.user_id.duplicated().any():
        raise ValueError("Expected one row per user")
    if set(users.variant) != {"control", "treatment"}:
        raise ValueError("Expected both experiment arms")
    if not users[STAGES].isin([True, False]).all().all():
        raise ValueError("Invalid funnel flags")
    for a, b in zip(STAGES, STAGES[1:]):
        if (users[b] & ~users[a]).any():
            raise ValueError("Invalid funnel sequence")
    if not np.isfinite(users.revenue).all() or (users.revenue < 0).any() or (users.loc[~users.purchase, "revenue"] != 0).any():
        raise ValueError("Invalid revenue")

def funnel(users):
    validate(users)
    counts = users.groupby("variant")[STAGES].sum()
    counts.insert(0, "assigned", users.groupby("variant").size())
    return counts.T

def experiment(users):
    validate(users)
    g = users.groupby("variant").purchase.agg(["sum", "count"]).loc[["treatment", "control"]]
    a, b = g.iloc[0], g.iloc[1]
    p1, p0 = a["sum"]/a["count"], b["sum"]/b["count"]
    _, p = proportions_ztest(g["sum"].to_numpy(), g["count"].to_numpy())
    lo, hi = confint_proportions_2indep(a["sum"], a["count"], b["sum"], b["count"], method="newcomb")
    return dict(control_rate=p0, treatment_rate=p1, absolute_lift=p1-p0,
                relative_lift=(p1/p0-1) if p0 else None, p_value=p, ci_low=lo, ci_high=hi)

def retention(users, visits, observation_end="2025-07-31"):
    end = pd.Timestamp(observation_end)
    u = users[["user_id", "signup"]].copy()
    u["signup"] = pd.to_datetime(u.signup)
    u["cohort"] = u.signup.dt.to_period("M")
    v = visits.merge(u, on="user_id", validate="many_to_one")
    v["visit_date"] = pd.to_datetime(v.visit_date)
    v = v[(v.visit_date >= v.signup) & (v.visit_date <= end)].copy()
    v["month"] = (v.visit_date.dt.year-v.signup.dt.year)*12 + v.visit_date.dt.month-v.signup.dt.month
    counts = v.groupby(["cohort","month"]).user_id.nunique().unstack(fill_value=0)
    rates = counts.reindex(u.cohort.unique(), fill_value=0).div(u.groupby("cohort").size(), axis=0)
    for c in rates.index:
        for m in rates.columns:
            if (c + int(m)).end_time.normalize() > end:
                rates.loc[c,m] = np.nan
    return rates.sort_index()
