import streamlit as st
from src.generate import generate
from src.analysis import funnel, experiment, retention

st.set_page_config(page_title="E-commerce Experiment", layout="wide")
st.title("E-commerce product analytics")
st.warning("Synthetic demonstration data — not evidence of real business impact.")
users, visits = generate()
st.metric("Assigned users", len(users))
st.metric("Revenue (simulated currency units)", f"{users.revenue.sum():,.2f}")
st.subheader("Conversion funnel")
st.bar_chart(funnel(users))
st.subheader("A/B test: purchase per assigned user")
result = experiment(users)
st.json({k: float(v) if v is not None else None for k,v in result.items()})
st.caption("Two-sided z-test; 95% Newcombe confidence interval for absolute lift.")
st.subheader("Monthly cohort retention")
st.dataframe(retention(users, visits).style.format("{:.1%}", na_rep="—"))
