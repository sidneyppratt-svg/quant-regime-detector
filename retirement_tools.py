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
