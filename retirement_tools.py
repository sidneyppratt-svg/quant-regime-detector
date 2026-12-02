# retirement_tools.py
# This module renders the 401(k) Monte Carlo Retirement Planner page on the Streamlit site.
# It simulates thousands of possible retirement outcomes based on user inputs
# and displays the probability that savings last through retirement.
# It is imported and called by app.py via retirement_tools.render()

import streamlit as st
import numpy as np
import matplotlib.pyplot as plt

def render():
    # ── Page Header ───────────────────────────────────────────────
    st.markdown("<div style='height:0.1rem;'></div>", unsafe_allow_html=True)
    st.markdown("# 401(k) Retirement Planner")
    st.markdown("""
    <p style="color:#333333; font-size:16px;">
    A Monte Carlo simulation tool that models thousands of possible retirement outcomes
    based on your savings, contributions, and spending — and calculates the probability
    your money lasts through retirement.
    </p>
    """, unsafe_allow_html=True)
    st.markdown("---")

    # ── Overview Section ──────────────────────────────────────────
    # Four info cards explaining what the tool does, how it works,
    # why it matters, and what assumptions it uses.
    # Styled to match the Python Market Models and SQL pages.
    st.markdown("### About This Tool")
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("""
        <div class="card">
            <h3>Overview</h3>
            <p>This tool runs a Monte Carlo simulation — the same mathematical technique
            used by professional financial planning software like eMoney Advisor and
            MoneyGuide Pro, which are the industry-standard platforms at firms like
            CAPTRUST and Baird.</p>
            <p>It models 1,000 possible futures for your retirement savings, each with
            randomly varying annual market returns, then calculates the percentage of
            scenarios where your money lasts through the end of your plan.</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="card">
            <h3>Key Features</h3>
            <p>
            • <b>1,000 simulated outcomes</b> — each path uses different randomly
            drawn annual returns, capturing the full range of market possibilities<br><br>
            • <b>Probability of success</b> — the percentage of simulations where
            savings last through the full retirement period<br><br>
            • <b>Color-coded verdict</b> — On Track (80%+), At Risk (60–80%),
            or Action Needed (below 60%)<br><br>
            • <b>Fan chart</b> — visualizes all 1,000 portfolio paths so you can
            see the spread of outcomes, not just an average<br><br>
            • <b>Adjustable assumptions</b> — change expected return, risk, and
            spending to model different scenarios<br><br>
            • <b>2026 IRS 401(k) limits</b> — shown as a reference, fully editable
            if limits are updated
            </p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="card">
            <h3>Methodology</h3>
            <p>The simulation runs in two phases:</p>
            <p><b>Accumulation Phase</b> (working years) — from your current age to
            retirement age, monthly contributions are added to the portfolio each month.
            Each month's return is randomly drawn from a normal distribution based on
            your expected annual return and volatility inputs, then converted to a
            monthly equivalent.</p>
            <p><b>Distribution Phase</b> (retirement years) — from retirement age
            through your plan-through age, monthly spending is withdrawn each month.
            The same random return process continues. If a simulation's balance hits
            zero, it stays at zero — money cannot go negative.</p>
            <p>Success is defined as ending the final month with a balance above $0.
            The success rate is the percentage of the 1,000 simulations that achieve
            this outcome.</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="card">
            <h3>Why It Matters</h3>
            <p>Retirement planning is the core of what firms like CAPTRUST do every day.
            The most important question a financial advisor answers for a client is:
            <i>"Will I run out of money?"</i></p>
            <p>Monte Carlo simulation is the industry standard method for answering it —
            because it accounts for the reality that markets don't deliver the same
            return every year. A simple straight-line projection can look fine on paper
            while hiding serious sequence-of-returns risk: a bad market early in
            retirement can be devastating even if long-run averages look okay.</p>
            <p>By running thousands of scenarios, this tool makes that uncertainty
            visible — the same way a professional advisor would present it to a client
            in a planning meeting.</p>
        </div>
        """, unsafe_allow_html=True)

    # ── Assumptions Card ──────────────────────────────────────────
    st.markdown("""
    <div class="card">
        <h3>Assumptions & Limitations</h3>
        <p>
        • <b>Returns are normally distributed</b> — real markets have fat tails
        (crashes happen more often than a normal distribution predicts). This is
        a standard simplification used in most planning tools.<br><br>
        • <b>Inflation is not modeled separately</b> — the expected return input
        should be entered as a real (inflation-adjusted) return if you want to
        account for purchasing power. The historical real return of the S&P 500
        is approximately 7% annually.<br><br>
        • <b>Contributions are fixed</b> — the model assumes the same monthly
        contribution every month through retirement age. It does not model
        salary increases or contribution changes over time.<br><br>
        • <b>For educational purposes only</b> — this tool is designed to
        demonstrate retirement planning concepts. It is not financial advice.
        Consult a qualified financial advisor for personalized planning.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    # ── IRS Limits Reference (editable) ──────────────────────────
    # Defaults to 2026 IRS 401(k) contribution limits.
    # Users can edit these if limits change or they want to model a different year.
    with st.expander("2026 IRS 401(k) Contribution Limits (click to view / edit)"):
        irs_limit   = st.number_input("Standard Annual Limit ($)", value=23500, step=500)
        irs_catchup = st.number_input("Catch-Up Contribution if Age 50+ ($)", value=7500, step=500)
        st.caption("Source: IRS.gov — updated annually each November for the following year.")

    st.markdown("### Your Information")

    # ── User Inputs ───────────────────────────────────────────────
    # Two columns so the form doesn't feel too long
    col1, col2 = st.columns(2)

    with col1:
        # Basic age and savings inputs
        current_age     = st.number_input("Current Age", min_value=18, max_value=80, value=22)
        retirement_age  = st.number_input("Retirement Age", min_value=50, max_value=80, value=65)
        current_savings = st.number_input("Current Savings Balance ($)", min_value=0, value=5000, step=1000)
        monthly_contrib = st.number_input("Monthly Contribution ($)", min_value=0, value=500, step=50)

    with col2:
        # Spending and market assumption inputs
        monthly_spending = st.number_input("Expected Monthly Spending in Retirement ($)", min_value=0, value=4000, step=100)
        expected_return  = st.slider("Expected Annual Return (%)", min_value=1.0, max_value=12.0, value=7.0, step=0.5)
        volatility       = st.slider("Annual Return Volatility / Risk (%)", min_value=1.0, max_value=25.0, value=15.0, step=0.5)
        end_age          = st.number_input("Plan Through Age", min_value=70, max_value=100, value=90)

    # ── Button with session state fix ────────────────────────────
    # session_state keeps results visible after Streamlit reruns the page
    if "run_sim" not in st.session_state:
        st.session_state.run_sim = False

    if st.button("Run Simulation", type="primary"):
        st.session_state.run_sim = True

    run = st.session_state.run_sim

    # ── Monte Carlo Simulation ────────────────────────────────────
    # Runs 1,000 simulations of portfolio growth month by month.
    # Each month's return is randomly drawn from a normal distribution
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

        num_simulations = 1000
        all_paths       = np.zeros((num_simulations, total_months + 1))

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
        # Y-axis is capped at the 95th percentile so outliers don't crush the visual.
        # Red shading marks the retirement phase. Dark line is the median path.
        st.markdown("### Simulated Portfolio Paths")
        fig, ax = plt.subplots(figsize=(10, 5))

        ages = np.linspace(current_age, end_age, total_months + 1)

        # Plot each simulation path in light gray
        for i in range(num_simulations):
            ax.plot(ages, all_paths[i] / 1e6, color="#CCCCCC", linewidth=0.4, alpha=0.5)

        # Highlight the median path in dark blue
        median_path = np.median(all_paths, axis=0)
        ax.plot(ages, median_path / 1e6, color="#1a1a2e", linewidth=2, label="Median Path")

        # Shade the retirement phase in light red
        ax.axvspan(retirement_age, end_age, alpha=0.08, color="#C62828", label="Retirement Phase")
        ax.axvline(retirement_age, color="#C62828", linewidth=1, linestyle="--")

        # Cap y-axis at 95th percentile so outliers don't crush the chart
        ax.set_ylim(0, np.percentile(all_paths, 95) / 1e6 * 1.2)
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
                   "This tool is for educational purposes only and does not "
                   "constitute financial advice.")
