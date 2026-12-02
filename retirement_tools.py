# retirement_tools.py
# This module renders the 401(k) Monte Carlo Retirement Planner page on the Streamlit site.
# It simulates thousands of possible retirement outcomes based on user inputs
# and displays the probability that savings last through retirement.
# It is imported and called by app.py via retirement_tools.render()

import streamlit as st
import numpy as np
import matplotlib.pyplot as plt

def render():
    # Page header and description shown at the top of the Retirement Tools section
    st.markdown("<div style='height:0.1rem;'></div>", unsafe_allow_html=True)
    st.markdown("# 401(k) Retirement Planner")
    st.markdown("""
    <p style="color:#333333; font-size:16px;">
    Enter your details below to simulate thousands of possible retirement outcomes
    and see the probability your savings last through retirement.
    </p>
    """, unsafe_allow_html=True)
    st.markdown("---")

    # ── IRS Limits Reference (editable) ──────────────────────────
    # Defaults to 2026 IRS 401(k) contribution limits.
    # Users can edit these if limits change or they want to model a different year.
    with st.expander("2026 IRS 401(k) Contribution Limits (click to view / edit)"):
        irs_limit = st.number_input("Standard Annual Limit ($)", value=23500, step=500)
        irs_catchup = st.number_input("Catch-Up Contribution if Age 50+ ($)", value=7500, step=500)
        st.caption("Source: IRS.gov — updated annually each November for the following year.")

    st.markdown("### Your Information")

    # ── User Inputs ───────────────────────────────────────────────
    # Two columns so the form doesn't feel too long
    col1, col2 = st.columns(2)

    with col1:
        # Basic age and savings inputs
        current_age      = st.number_input("Current Age", min_value=18, max_value=80, value=22)
        retirement_age   = st.number_input("Retirement Age", min_value=50, max_value=80, value=65)
        current_savings  = st.number_input("Current Savings Balance ($)", min_value=0, value=5000, step=1000)
        monthly_contrib  = st.number_input("Monthly Contribution ($)", min_value=0, value=500, step=50)

    with col2:
        # Spending and market assumption inputs
        monthly_spending = st.number_input("Expected Monthly Spending in Retirement ($)", min_value=0, value=4000, step=100)
        expected_return  = st.slider("Expected Annual Return (%)", min_value=1.0, max_value=12.0, value=7.0, step=0.5)
        volatility       = st.slider("Annual Return Volatility / Risk (%)", min_value=1.0, max_value=25.0, value=15.0, step=0.5)
        end_age          = st.number_input("Plan Through Age", min_value=70, max_value=100, value=90)

    # Run simulation button — nothing happens until the user clicks this
    run = st.button("Run Simulation", type="primary")
