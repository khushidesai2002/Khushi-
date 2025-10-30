"""
Streamlit app: Low-Risk Investment Options (India) — editable table, presets, chart, downloads

Save as: app.py
Run: pip install streamlit pandas altair openpyxl
     streamlit run app.py

Author: ChatGPT (GPT-5 Thinking mini)
License: MIT (use/modify as you wish)
"""

import streamlit as st
import pandas as pd
import altair as alt
import io

st.set_page_config(page_title="Low-Risk Investment Planner (India)", layout="wide")

# ---- Helper data / defaults ----
DEFAULT_DATA = [
    # #, Asset class, Risk (qualitative), Typical annual return (approx.), Time horizon, Suggested % allocation, Short justification
    [1, "Bank Fixed Deposits (FDs)", "Very low (with bank/limit caveats)", "5–8% (varies by bank/tenor)", "1–5 yrs ladders", 15, "Simple, predictable interest and liquidity; ladder across tenors. Deposits insured up to ₹5 lakh per bank (DICGC)."],
    [2, "Public Provident Fund (PPF)", "Very low", "Govt-set rate (historically ~6–8%)", "15 yrs (lock-in) — long term", 10, "Tax-efficient (E-E-E), government-backed long-term safety for retirement corpus."],
    [3, "Employee Provident Fund (EPF) / Voluntary PF top-ups", "Very low", "Historically ~8–9% (subject to govt notifications)", "Long (to retirement)", 8, "If eligible, EPF gives tax-efficient, relatively high guaranteed returns — keep as core safe allocation."],
    [4, "Senior Citizen Savings Scheme (SCSS)", "Very low (for eligible ages)", "Scheme rate set by Govt (typically higher than FDs)", "5 yrs (can extend)", 10, "Excellent safe income option if eligible (≥60; or 55–59 recently retired under conditions)."],
    [5, "Post Office Schemes (NSC / POMIS / Others)", "Very low", "5–7% (scheme dependent)", "3–15 yrs (scheme dependent)", 5, "Government post-office products are safe; useful for smaller sums and diversification."],
    [6, "Government securities (G-Secs) & T-Bills (via RBI / gilt funds)", "Very low", "T-bill yields / G-sec yields vary — comparable to low single to mid %", "Short to long (T-bills: <1 yr; G-secs: 1–30 yrs)", 10, "Direct sovereign debt provides high safety; use to match cash-flow needs or as ballast."],
    [7, "Sovereign Gold Bonds (SGBs)", "Low–mod (inflation hedge)", "Linked to gold price; plus fixed interest (~2.5% p.a.)", "8 yrs (with early redemption windows)", 5, "Gold acts as an inflation/uncorrelated hedge; SGBs avoid jewellery making charges and carry govt backing."],
    [8, "Liquid / Ultra-short Debt Mutual Funds", "Very low", "3–7% (market/short-rate dependent)", "<1 yr (parking surplus)", 6, "High liquidity, low volatility — useful for emergency funds and short-term parking."],
    [9, "Short-duration Debt Mutual Funds", "Low", "5–8%", "1–3 yrs", 6, "Slightly higher yield than liquid funds while keeping interest-rate sensitivity modest."],
    [10, "High-grade Corporate Bond Funds / AAA Corporate FDs", "Low–moderate", "6–9% (credit risk premium over govt)", "1–5 yrs", 4, "Incremental yield over bank FDs and govts; prefer high-credit-quality issuers/funds."],
    [11, "Fixed Maturity Plans (FMPs) / Debt ladders", "Low", "5–9% (depending on portfolio)", "Match maturity to need (1–5 yrs)", 4, "Closed-ended debt structures with known maturity and cash flows."],
    [12, "Conservative Hybrid / Debt-oriented Balanced Funds", "Low", "6–9%", "3–7 yrs", 5, "Small equity allocation (10–25%) for modest growth while primary exposure remains debt."],
    [13, "National Pension System (NPS) — Conservative (mostly govt/debt)", "Low", "6–9% (depends on asset mix)", "Long (until retirement / exit rules)", 5, "Tax benefits + regulated pension instrument; choose conservative fund options for low-risk exposure."],
    [14, "Immediate Annuity / Insurance Pension (guaranteed income)", "Very low", "Depends on plan (annuity rate)", "Lifetime / long term", 5, "For guaranteed lifetime income; hedges longevity risk."],
    [15, "Listed REITs (small allocation)", "Low–moderate (market risk + property cycle)", "5–9% (dividends + price moves)", "3–7 yrs (liquid but cyclical)", 2, "Real-estate exposure without buying property; keep allocation small in a conservative portfolio."],
]

PRESET_SCENARIOS = {
    "Default": None,  # keep as-is
    "Conservative (more cash/govt)": {
        1: 18, 2: 12, 3: 8, 4: 12, 5: 6, 6: 12, 7: 3, 8: 8, 9: 6, 10: 4, 11: 4, 12: 3, 13: 5, 14: 5, 15: 1
    },
    "Moderate (small more growth)": {
        1: 12, 2: 10, 3: 7, 4: 8, 5: 4, 6: 10, 7: 6, 8: 6, 9: 6, 10: 5, 11: 3, 12: 8, 13: 6, 14: 5, 15: 4
    },
    "Tax-efficient (focus on E-E-E instruments)": {
        1: 10, 2: 18, 3: 10, 4: 6, 5: 4, 6: 10, 7: 4, 8: 6, 9: 5, 10: 4, 11: 4, 12: 4, 13: 10, 14: 4, 15: 2
    },
    "Retiree Income (steady income focus)": {
        1: 20, 2: 8, 3: 10, 4: 15, 5: 6, 6: 12, 7: 3, 8: 4, 9: 5, 10: 5, 11: 3, 12: 1, 13: 4, 14: 2, 15: 0
    }
}

# ---- Utility functions ----
def df_from_default():
    df = pd.DataFrame(DEFAULT_DATA, columns=[
        "No", "Asset class", "Risk (qualitative)", "Typical annual return (approx.)",
        "Time horizon", "Suggested % allocation", "Short justification"
    ])
    return df

def apply_preset_to_df(df, preset):
    if preset is None:
        return df.copy()
    preset_map = PRESET_SCENARIOS.get(preset)
    if not preset_map:
        return df.copy()
    df2 = df.copy()
    # apply preset by matching "No" column
    df2["Suggested % allocation"] = df2["No"].map(lambda n: preset_map.get(n, df2.loc[df2["No"]==n, "Suggested % allocation"].values[0]))
    return df2

def normalize_allocations(df):
    """If allocations don't sum to 100, offer normalized percentages (proport
