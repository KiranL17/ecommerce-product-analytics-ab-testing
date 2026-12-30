"""Reproducible synthetic experiment; not real customer data."""
from pathlib import Path
import numpy as np
import pandas as pd

def generate(n=20000, seed=42):
    rng = np.random.default_rng(seed)
    variant = rng.choice(["control", "treatment"], n)
    signup = pd.Timestamp("2025-01-01") + pd.to_timedelta(rng.integers(0, 90, n), unit="D")
    view = rng.random(n) < .85
    cart = view & (rng.random(n) < .35)
    checkout = cart & (rng.random(n) < .65)
    purchase = checkout & (rng.random(n) < np.where(variant == "control", .55, .62))
    users = pd.DataFrame(dict(user_id=np.arange(n), variant=variant, signup=signup,
        view=view, cart=cart, checkout=checkout, purchase=purchase,
        revenue=np.where(purchase, rng.gamma(3, 25, n).round(2), 0)))
    visits = []
    for month in range(4):
        active = rng.random(n) < (1 if month == 0 else .65 ** month)
        date = signup + pd.to_timedelta(30 * month, unit="D")
        visits.append(pd.DataFrame({"user_id": users.user_id[active], "visit_date": date[active]}))
    return users, pd.concat(visits, ignore_index=True)

if __name__ == "__main__":
    out = Path("data/generated")
    out.mkdir(parents=True, exist_ok=True)
    users, visits = generate()
    users.to_csv(out / "users.csv", index=False)
    visits.to_csv(out / "visits.csv", index=False)
