import pytest
from src.generate import generate
from src.analysis import validate, funnel, experiment, retention

def test_pipeline():
    u,v = generate()
    validate(u)
    f = funnel(u)
    assert (f.diff().iloc[1:] <= 0).all().all()
    e = experiment(u)
    assert 0 <= e["p_value"] <= 1
    assert e["ci_low"] <= e["absolute_lift"] <= e["ci_high"]
    r = retention(u,v)
    assert r[0].eq(1).all()
    assert r.stack().between(0,1).all()

def test_duplicate_rejected():
    u,_ = generate(100)
    u.loc[1,"user_id"] = u.loc[0,"user_id"]
    with pytest.raises(ValueError):
        validate(u)
