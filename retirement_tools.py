# retirement_tools.py
# This module renders the 401(k) Monte Carlo Retirement Planner page on the Streamlit site.
# It simulates thousands of possible retirement outcomes based on user inputs
# and displays the probability that savings last through retirement.
# It is imported and called by app.py via retirement_tools.render()

import streamlit as st
import numpy as np
import matplotlib.pyplot as plt

def run_simulation(current_age, retirement_age, end_age,
                   current_savings, monthly_contrib,
                   monthly_spending, expected_return, volatility,
                   num_simulations=1000):
    """
    Runs a Monte Carlo retirement simulation.
    Returns all_paths array and success_rate percentage.
    Each simulation draws random monthly returns from a normal distribution
    and models both the accumulation and distribution phases of retirement.
    """
    monthly_return = (1 + expected_return / 100) ** (1 / 12) - 1
    monthly_vol    = (volatility / 100) / (12 ** 0.5)

    months_to_retire = (retirement_age - current_age) * 12
    months_in_retire = (end_age - retirement_age) * 12
    total_months     = months_to_retire + months_in_retire

    all_paths = np.zeros((num_simulations, total_months + 1))

    for i in range(num_simulations):
        balance = float(current_savings)
        all_paths[i, 0] = balance

        # Accumulation phase: add monthly contributions each month
        for m in range(1, months_to_retire + 1):
            r = np.random.normal(monthly_return, monthly_vol)
            balance = balance * (1 + r) + monthly_contrib
            all_paths[i, m] = balance

        # Distribution phase: withdraw monthly spending each month
        for m in range(months_to_retire + 1, total_months + 1):
            r = np.random.normal(monthly_return, monthly_vol)
            balance = balance * (1 + r) - monthly_spending
            balance = max(balance, 0)  # portfolio cannot go below zero
            all_paths[i, m] = balance

    # Success = money still remaining at the end of the plan
    success_rate = np.sum(all_paths[:, -1] > 0) / num_simulations * 100
    return all_paths, success_rate, months_to_retire, total_months


def render():
    # ── Page Header ───────────────────────────────────────────────
    # Matches the title + attribution format used on the Python model pages
    st.markdown("<div style='height:0.1rem;'></div>", unsafe_allow_html=True)

    col_title, col_results = st.columns([1.2, 1])

    with col_title:
        st.markdown("## 401(k) Retirement Planner")
        st.markdown(
            "<p style='color:#555555; font-size:14px; margin-top:-0.5rem;'>"
            "Monte Carlo Retirement Simulation | Sidney Pratt</p>",
            unsafe_allow_html=True)

    # Verdict color and label based on success rate
    def verdict(rate):
        if rate >= 80:
            return "#2E7D32", "ON TRACK"
        elif rate >= 60:
            return "#E65100", "AT RISK"
        else:
            return "#C62828", "ACTION NEEDED"

    # Initialize session state with default simulation on first load
    # After user runs their own simulation, session state updates to their results
    if "sim_results" not in st.session_state:
        DEFAULT = dict(
            current_age=22, retirement_age=65, end_age=90,
            current_savings=5000, monthly_contrib=500,
            monthly_spending=4000, expected_return=7.0, volatility=15.0
        )
        paths, rate, _, _ = run_simulation(**DEFAULT)
        final = paths[:, -1]
        st.session_state.sim_results = {
            "rate":    rate,
            "median":  np.median(final),
            "best":    np.percentile(final, 90),
            "worst":   np.percentile(final, 10),
            "label":   "Default (Age 22 → 65 → 90)",
            "is_default": True
        }

    r = st.session_state.sim_results
    r_color, r_label = verdict(r["rate"])

    with col_results:
        # Results card — shows default on load, updates when user runs simulation
        st.markdown(f"""
        <div style="border:1.5px solid {r_color}; border-radius:10px;
                    padding:1rem 1.4rem; background:#fafafa;">
            <div style="font-size:12px; color:#555; font-weight:bold;
                        letter-spacing:0.05em;">LATEST RESULTS — {r["label"].upper()}</div>
            <table style="width:100%; margin-top:0.5rem; font-size:14px;">
                <tr>
                    <td style="color:#333;">Success Rate</td>
                    <td style="text-align:right; font-weight:bold;
                               color:{r_color};">{r["rate"]:.1f}% — {r_label}</td>
                </tr>
                <tr>
                    <td style="color:#333;">Median Ending Balance</td>
                    <td style="text-align:right; font-weight:bold;">
                        ${r["median"]:,.0f}</td>
                </tr>
                <tr>
                    <td style="color:#333;">Best Case (90th pct)</td>
                    <td style="text-align:right; font-weight:bold;">
                        ${r["best"]:,.0f}</td>
                </tr>
                <tr>
                    <td style="color:#333;">Worst Case (10th pct)</td>
                    <td style="text-align:right; font-weight:bold;">
                        ${r["worst"]:,.0f}</td>
                </tr>
            </table>
            <div style="font-size:11px; color:#888; margin-top:0.5rem;">
                {"Showing default scenario — adjust inputs below and click Run Simulation" if r["is_default"] else "Showing your custom scenario"}
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    # ── Overview Section ──────────────────────────────────────────
    # Four info cards explaining what the tool does, how it works,
    # why it matters, and what assumptions it uses.
    # Uses static-section class to match the Python model pages.
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("""
        <div class="static-section">
            <h3>Overview</h3>
            <p>This tool runs a Monte Carlo simulation — the same mathematical technique
            used by professional financial planning software like eMoney Advisor and
            MoneyGuide Pro, the industry-standard platforms at wealth management firms.</p>
            <p>It models 1,000 possible futures for a retirement savings portfolio,
            each with randomly varying annual market returns, then calculates the
            percentage of scenarios where savings last through the end of the plan.</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="static-section">
            <h3>Key Features</h3>
            <p>
            • <b>1,000 simulated outcomes</b> — each path uses different randomly
            drawn monthly returns, capturing the full range of market possibilities<br><br>
            • <b>Probability of success</b> — the percentage of simulations where
            savings last through the full retirement period<br><br>
            • <b>Color-coded verdict</b> — On Track (80%+), At Risk (60–80%),
            or Action Needed (below 60%)<br><br>
            • <b>Fan chart</b> — visualizes all 1,000 portfolio paths so you can
            see the spread of outcomes, not just an average<br><br>
            • <b>Adjustable assumptions</b> — change expected return, risk, and
            spending to model different scenarios<br><br>
            • <b>2026 IRS 401(k) limits</b> — shown as a reference, editable
            if limits are updated
            </p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="static-section">
            <h3>Why It Matters</h3>
            <p>Retirement planning sits at the core of wealth management. The most
            important question a financial advisor answers for a client is:
            <i>"Will I run out of money?"</i></p>
            <p>Monte Carlo simulation is the industry standard method for answering it —
            because it accounts for the reality that markets don't deliver the same
            return every year. A simple straight-line projection can look fine on paper
            while hiding serious sequence-of-returns risk: a bad market early in
            retirement can be devastating even if long-run averages look okay.</p>
            <p>By running thousands of scenarios, this tool makes uncertainty visible —
            the same way a professional advisor presents retirement projections to a
            client in a planning meeting.</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="static-section">
            <h3>Methodology</h3>
            <p>The simulation runs in two phases:</p>
            <p><b>Accumulation Phase</b> — from current age to retirement age,
            monthly contributions are added each month. Each month's return is randomly
            drawn from a normal distribution based on the expected annual return and
            volatility inputs, converted to a monthly equivalent.</p>
            <p><b>Distribution Phase</b> — from retirement age through the plan-through
            age, monthly spending is withdrawn. The same random return process continues.
            If a balance hits zero it stays at zero — money cannot go negative.</p>
            <p>Success is defined as ending the final month with a balance above $0.
            The success rate is the percentage of 1,000 simulations that achieve this.</p>
        </div>
        """, unsafe_allow_html=True)

    # ── Assumptions Card ──────────────────────────────────────────
    st.markdown("""
    <div class="static-section">
        <h3>Assumptions & Limitations</h3>
        <p>
        • <b>Returns are normally distributed</b> — real markets have fat tails
        (crashes happen more often than a normal distribution predicts). This is
        a standard simplification used in most planning tools.<br><br>
        • <b>Inflation is not modeled separately</b> — the expected return input
        should be entered as a real (inflation-adjusted) return to account for
        purchasing power. The historical real return of the S&P 500 is approximately
        7% annually, which is the default.<br><br>
        • <b>Contributions are fixed</b> — the model assumes the same monthly
        contribution every month through retirement age. It does not model salary
        increases or contribution step-ups over time.<br><br>
        • <b>For educational purposes only</b> — this tool is designed to demonstrate
        retirement planning concepts and is not financial advice. Consult a qualified
        financial advisor for personalized planning.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    # ── IRS Limits Reference (editable) ──────────────────────────
    # Defaults to 2026 IRS 401(k) contribution limits.
    # Users can edit if limits change or they want to model a different year.
    with st.expander("2026 IRS 401(k) Contribution Limits (click to view / edit)"):
        irs_limit   = st.number_input("Standard Annual Limit ($)", value=23500, step=500)
        irs_catchup = st.number_input("Catch-Up Contribution if Age 50+ ($)", value=7500, step=500)
        st.caption("Source: IRS.gov — updated annually each November for the following year.")

    st.markdown("### Run Your Scenario")

    # ── User Inputs ───────────────────────────────────────────────
    col1, col2 = st.columns(2)

    with col1:
        current_age = st.number_input("Current Age", min_value=18, max_value=80, value=22)
        st.caption("Your age today — the starting point of the simulation.")

        retirement_age = st.number_input("Retirement Age", min_value=50, max_value=80, value=65)
        st.caption("The age you plan to stop working and start withdrawing from savings. "
                   "Full Social Security retirement age is 67 for those born after 1960.")

        current_savings = st.number_input("Current Savings Balance ($)", min_value=0, value=5000, step=1000)
        st.caption("Your total retirement savings today across all accounts "
                   "(401k, IRA, Roth, etc.).")

        monthly_contrib = st.number_input("Monthly Contribution ($)", min_value=0, value=500, step=50)
        st.caption("How much you contribute to retirement savings each month. "
                   f"The 2026 IRS 401(k) limit is $23,500/year (~$1,958/month).")

    with col2:
        monthly_spending = st.number_input("Expected Monthly Spending in Retirement ($)", min_value=0, value=4000, step=100)
        st.caption("How much you expect to spend per month in retirement. "
                   "The average retired household spends ~$4,800/month (BLS 2024).")

        expected_return = st.slider("Expected Annual Return (%)", min_value=1.0, max_value=12.0, value=7.0, step=0.5)
        st.caption("The average annual return you expect from your portfolio. "
                   "The historical real (inflation-adjusted) return of the S&P 500 is ~7%.")

        volatility = st.slider("Annual Return Volatility / Risk (%)", min_value=1.0, max_value=25.0, value=15.0, step=0.5)
        st.caption("How much your returns vary year to year. Higher = more risk. "
                   "The S&P 500 has historically had ~15% annual volatility.")

        end_age = st.number_input("Plan Through Age", min_value=70, max_value=100, value=90)
        st.caption("The age your plan runs through. Planning to 90 is standard; "
                   "use 95 or 100 if longevity runs in your family.")

    # ── Button with session state ─────────────────────────────────
    # session_state keeps results visible after Streamlit reruns the page
    if "run_sim" not in st.session_state:
        st.session_state.run_sim = False

    if st.button("↻ Run Simulation", type="primary"):
        st.session_state.run_sim = True

    # ── Custom Simulation Results ─────────────────────────────────
    # Only shown after the user clicks Run Simulation with their own inputs
    if st.session_state.run_sim:
        all_paths, success_rate, months_to_retire, total_months = run_simulation(
            current_age=current_age,
            retirement_age=retirement_age,
            end_age=end_age,
            current_savings=current_savings,
            monthly_contrib=monthly_contrib,
            monthly_spending=monthly_spending,
            expected_return=expected_return,
            volatility=volatility
        )

        # Update the top results card with the new simulation results
        final_b = all_paths[:, -1]
        st.session_state.sim_results = {
            "rate":    success_rate,
            "median":  np.median(final_b),
            "best":    np.percentile(final_b, 90),
            "worst":   np.percentile(final_b, 10),
            "label":   f"Age {current_age} → {retirement_age} → {end_age}",
            "is_default": False
        }

        s_color, s_label = verdict(success_rate)

        st.markdown("---")
        st.markdown("### Your Simulation Results")

        # Large probability display
        st.markdown(f"""
        <div style="background:#f9f9f9; border:1.5px solid {s_color}; border-radius:12px;
                    padding:1.5rem; text-align:center; margin-bottom:1rem;">
            <div style="font-size:14px; color:#555;">
                Probability of Not Running Out of Money</div>
            <div style="font-size:48px; font-weight:bold; color:{s_color};">
                {success_rate:.1f}%</div>
            <div style="font-size:20px; font-weight:bold; color:{s_color};">
                {s_label}</div>
        </div>
        """, unsafe_allow_html=True)

        # Key stats
        final_balances = all_paths[:, -1]
        col1, col2, col3 = st.columns(3)
        col1.metric("Median Ending Balance", f"${np.median(final_balances):,.0f}")
        col2.metric("Best Case (90th pct)",  f"${np.percentile(final_balances, 90):,.0f}")
        col3.metric("Worst Case (10th pct)", f"${np.percentile(final_balances, 10):,.0f}")

        # Parameters used — shows exactly what inputs drove the simulation
        st.markdown(f"""
        <div style="background:#f9f9f9; border:1px solid #ddd; border-radius:10px;
                    padding:1rem 1.4rem; margin-top:1rem;">
            <div style="font-size:13px; font-weight:bold; color:#333;
                        margin-bottom:0.5rem;">Parameters Used</div>
            <table style="width:100%; font-size:13px; color:#444;">
                <tr>
                    <td style="padding:2px 0;">Current Age</td>
                    <td style="text-align:right; font-weight:bold;">{current_age}</td>
                    <td style="padding:2px 0; padding-left:2rem;">Retirement Age</td>
                    <td style="text-align:right; font-weight:bold;">{retirement_age}</td>
                </tr>
                <tr>
                    <td style="padding:2px 0;">Plan Through Age</td>
                    <td style="text-align:right; font-weight:bold;">{end_age}</td>
                    <td style="padding:2px 0; padding-left:2rem;">Years to Retirement</td>
                    <td style="text-align:right; font-weight:bold;">{retirement_age - current_age}</td>
                </tr>
                <tr>
                    <td style="padding:2px 0;">Current Savings</td>
                    <td style="text-align:right; font-weight:bold;">${current_savings:,.0f}</td>
                    <td style="padding:2px 0; padding-left:2rem;">Monthly Contribution</td>
                    <td style="text-align:right; font-weight:bold;">${monthly_contrib:,.0f}</td>
                </tr>
                <tr>
                    <td style="padding:2px 0;">Monthly Spending in Retirement</td>
                    <td style="text-align:right; font-weight:bold;">${monthly_spending:,.0f}</td>
                    <td style="padding:2px 0; padding-left:2rem;">Annual Spending in Retirement</td>
                    <td style="text-align:right; font-weight:bold;">${monthly_spending * 12:,.0f}</td>
                </tr>
                <tr>
                    <td style="padding:2px 0;">Expected Annual Return</td>
                    <td style="text-align:right; font-weight:bold;">{expected_return:.1f}%</td>
                    <td style="padding:2px 0; padding-left:2rem;">Annual Volatility / Risk</td>
                    <td style="text-align:right; font-weight:bold;">{volatility:.1f}%</td>
                </tr>
                <tr>
                    <td style="padding:2px 0;">Simulations Run</td>
                    <td style="text-align:right; font-weight:bold;">1,000</td>
                    <td style="padding:2px 0; padding-left:2rem;">Simulation Method</td>
                    <td style="text-align:right; font-weight:bold;">Monte Carlo (Normal Distribution)</td>
                </tr>
            </table>
        </div>
        """, unsafe_allow_html=True)

        # ── Fan Chart ─────────────────────────────────────────────
        # Shows all 1,000 simulated portfolio paths over time.
        # Y-axis capped at 95th percentile so outliers don't crush the visual.
        # Red dashed line and shading mark the start of the retirement phase.
        st.markdown("### Simulated Portfolio Paths")
        fig, ax = plt.subplots(figsize=(10, 5))

        ages = np.linspace(current_age, end_age, total_months + 1)

        # Light gray paths for all simulations
        for i in range(1000):
            ax.plot(ages, all_paths[i] / 1e6, color="#CCCCCC", linewidth=0.4, alpha=0.5)

        # Dark median path
        median_path = np.median(all_paths, axis=0)
        ax.plot(ages, median_path / 1e6, color="#1a1a2e", linewidth=2, label="Median Path")

        # Retirement phase shading
        ax.axvspan(retirement_age, end_age, alpha=0.08, color="#C62828", label="Retirement Phase")
        ax.axvline(retirement_age, color="#C62828", linewidth=1, linestyle="--")

        # Cap y-axis at 95th percentile so outliers don't crush the chart
        ax.set_ylim(0, np.percentile(all_paths, 95) / 1e6 * 1.2)
        ax.set_xlabel("Age")
        ax.set_ylabel("Portfolio Value ($M)")
        ax.set_title(
            f"1,000 Simulated Retirement Outcomes  |  {success_rate:.1f}% Success Rate")
        ax.legend()
        ax.grid(True, alpha=0.3)
        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

        st.caption(
            "Based on 1,000 Monte Carlo simulations using your inputs. "
            "Past market behavior does not guarantee future results. "
            "This tool is for educational purposes only and does not "
            "constitute financial advice.")
