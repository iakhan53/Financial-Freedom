import os
import streamlit as st
import pandas as pd
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="Financially Free Planner 🇵🇰", page_icon="💰", layout="wide")

# ---------------- Sidebar ----------------
with st.sidebar:
    st.header("⚙️ Settings")
    api_key = st.text_input("Groq API Key", value=os.getenv("GROQ_API_KEY", ""), type="password")
    model = st.selectbox(
        "Groq Model",
        ["llama-3.3-70b-versatile", "llama-3.1-8b-instant", "llama-3.2-3b-preview"],
    )
    st.divider()
    st.subheader("Budget Rule (%)")
    essentials = st.slider("Essentials (rent, food, bills)", 0, 100, 50)
    savings = st.slider("Savings / Investing", 0, 100, 30)
    emergency = st.slider("Emergency / Financial Freedom", 0, 100, 15)
    fun = st.slider("Personal / Fun", 0, 100, 5)
    total = essentials + savings + emergency + fun
    if total != 100:
        st.warning(f"⚠️ Percentages add up to {total}% — should be 100%.")

# ---------------- Header ----------------
st.title("💰 How to Be Financially Free 🇵🇰")
st.caption("Enter your monthly salary → split it smartly → get AI-powered advice from Groq.")

# ---------------- Input ----------------
col1, col2 = st.columns([1, 1])
with col1:
    salary = st.number_input("Monthly Salary (PKR)", min_value=0, value=165000, step=5000)
with col2:
    currency = st.text_input("Currency symbol", value="₨")

# ---------------- Calculations ----------------
def split(salary, pct):
    return salary * pct / 100

rows = [
    {"Category": "Essentials", "Percent": f"{essentials}%", "Amount": split(salary, essentials)},
    {"Category": "Savings / Investing", "Percent": f"{savings}%", "Amount": split(salary, savings)},
    {"Category": "Emergency / Freedom Fund", "Percent": f"{emergency}%", "Amount": split(salary, emergency)},
    {"Category": "Personal / Fun", "Percent": f"{fun}%", "Amount": split(salary, fun)},
]
df = pd.DataFrame(rows)

# ---------------- Output ----------------
st.subheader("📊 Your Monthly Allocation")
st.dataframe(df, use_container_width=True, hide_index=True)

# Quick example from the video
st.markdown("### 🧮 Quick Examples (from the video)")
ex1, ex2, ex3 = st.columns(3)
ex1.metric("165,000 × 5%", f"₨ {165000*0.05:,.0f}")
ex2.metric("300,000 × 15%", f"₨ {300000*0.15:,.0f}")
ex3.metric("300,000 × 0.05", f"₨ {300000*0.05:,.0f}")

# ---------------- Groq Advice ----------------
st.subheader("🤖 AI Financial Advisor (Groq)")
if st.button("Generate personalized advice"):
    if not api_key:
        st.error("Enter your Groq API key in the sidebar.")
        st.stop()
    if total != 100:
        st.error("Fix the percentages first — they must add up to 100%.")
        st.stop()

    client = Groq(api_key=api_key)
    prompt = f"""
You are a personal finance advisor for someone in Pakistan earning {currency}{salary:,.0f} per month.
Suggested split:
- Essentials: {essentials}% = {currency}{split(salary, essentials):,.0f}
- Savings/Investing: {savings}% = {currency}{split(salary, savings):,.0f}
- Emergency/Freedom Fund: {emergency}% = {currency}{split(salary, emergency):,.0f}
- Personal/Fun: {fun}% = {currency}{split(salary, fun):,.0f}

Give practical, Pakistan-specific advice:
1) Best low-risk ways to save (Islamic banking, mutual funds, gold, National Savings).
2) How to build a 6-month emergency fund.
3) One actionable tip to reduce essentials spend this month.
Keep it concise, max 220 words, bullet points.
"""
    try:
        stream = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=600,
            stream=True,
        )
        placeholder = st.empty()
        text = ""
        for chunk in stream:
            text += chunk.choices[0].delta.content or ""
            placeholder.markdown(text + "▌")
        placeholder.markdown(text)
    except Exception as e:
        st.error(f"Groq error: {e}")

# ---------------- Footer ----------------
st.divider()
st.caption("Rule of thumb: 50 / 30 / 15 / 5 — adjust to taste. Built with Streamlit + Groq.")