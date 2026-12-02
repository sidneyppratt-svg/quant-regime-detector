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

    # ── Monte Carlo Simulation ────────────────────────────────────
    # Runs 1,000 simulations of portfolio growth year by year.
    # Each year's return is randomly drawn from a normal distribution
    # based on the user's expected return and volatility inputs.
    # Counts how many simulations end with money still remaining.

    if run:
        # Convert annual inputs to monthly for the simulation
        monthly_return = (1 + expected_return / 100) ** (1 / 12) - 1
        monthly_vol    = (volatility / 100) / (12 ** 0.5)

        years_to_retire  = retirement_age - current_age
        years_in_retire  = end_age - retirement_age
        months_to_retire = years_to_retire * 12
        months_in_retire = years_in_retire * 12
        total_months     = months_to_retire + months_in_retire

        num_simulations  = 1000
        all_paths        = np.zeros((num_simulations, total_months + 1))

        for i in range(num_simulations):
            balance = float(current_savings)
            all_paths[i, 0] = balance

            # Accumulation phase: contributing to the portfolio each month
            for m in range(1, months_to_retire + 1):
                r = np.random.normal(monthly_return, monthly_vol)
                balance = balance * (1 + r) + monthly_contrib
                all_paths[i, m] = balance

            # Distribution phase: withdrawing monthly spending each month
            for m in range(months_to_retire + 1, total_months + 1):
                r = np.random.normal(monthly_return, monthly_vol)
                balance = balance * (1 + r) - monthly_spending
                balance = max(balance, 0)  # portfolio cannot go below zero
                all_paths[i, m] = balance

        # Count simulations where money lasted through the full retirement period
        success_count = np.sum(all_paths[:, -1] > 0)
        success_rate  = success_count / num_simulations * 100

        # ── Verdict ───────────────────────────────────────────────
        # Color-coded result based on probability of success
        if success_rate >= 80:
            verdict_color = "#2E7D32"
            verdict_label = "On Track"
        elif success_rate >= 60:
            verdict_color = "#E65100"
            verdict_label = "At Risk"
        else:
            verdict_color = "#C62828"
            verdict_label = "Action Needed"

        st.markdown("---")
        st.markdown("### Simulation Results")

        # Display the probability of success as a large colored metric
        st.markdown(f"""
        <div style="background:#f9f9f9; border:1px solid #ddd; border-radius:12px;
                    padding:1.5rem; text-align:center; margin-bottom:1rem;">
            <div style="font-size:14px; color:#555;">Probability of Not Running Out of Money</div>
            <div style="font-size:48px; font-weight:bold; color:{verdict_color};">{success_rate:.1f}%</div>
            <div style="font-size:20px; font-weight:bold; color:{verdict_color};">{verdict_label}</div>
        </div>
        """, unsafe_allow_html=True)

        # Key statistics across all simulations
        final_balances = all_paths[:, -1]
        col1, col2, col3 = st.columns(3)
        col1.metric("Median Ending Balance", f"${np.median(final_balances):,.0f}")
        col2.metric("Best Case (90th pct)",  f"${np.percentile(final_balances, 90):,.0f}")
        col3.metric("Worst Case (10th pct)", f"${np.percentile(final_balances, 10):,.0f}")

        # ── Chart ─────────────────────────────────────────────────
        # Fan chart showing all 1,000 simulated portfolio paths over time.
        # Green shading = accumulation phase, gray shading = retirement phase.
        st.markdown("### Simulated Portfolio Paths")
        fig, ax = plt.subplots(figsize=(10, 5))

        ages = np.linspace(current_age, end_age, total_months + 1)

        # Plot each simulation path in light gray
        for i in range(num_simulations):
            ax.plot(ages, all_paths[i] / 1e6, color="#CCCCCC", linewidth=0.4, alpha=0.5)

        # Highlight the median path in dark blue
        median_path = np.median(all_paths, axis=0)
        ax.plot(ages, median_path / 1e6, color="#1a1a2e", linewidth=2, label="Median Path")

        # Shade the retirement phase
        ax.axvspan(retirement_age, end_age, alpha=0.08, color="#C62828", label="Retirement")
        ax.axvline(retirement_age, color="#C62828", linewidth=1, linestyle="--")

        ax.set_xlabel("Age")
        ax.set_ylabel("Portfolio Value ($M)")
        ax.set_title(f"1,000 Simulated Retirement Outcomes  |  {success_rate:.1f}% Success Rate")
        ax.legend()
        ax.grid(True, alpha=0.3)
        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

        st.caption("Based on 1,000 Monte Carlo simulations using your inputs. "
                   "Past market behavior does not guarantee future results. "
                   "This tool is for educational purposes only.")
