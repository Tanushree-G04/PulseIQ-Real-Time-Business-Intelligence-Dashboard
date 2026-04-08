#open api : cd api 
# Run FastAPI server: uvicorn main:app --reload
#open streamlit: streamlit run app/app.py

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import requests

# -------------------- PAGE CONFIG --------------------
st.set_page_config(
    page_title="PulseIQ Dashboard",
    page_icon="📊",
    layout="wide"
)

# -------------------- CUSTOM STYLING --------------------
st.markdown(
    """
    <style>
    /* Main background */
    .stApp {
        background-color: #17323d;
    }

    /* Make all text white */
    h1, h2, h3, h4, h5, h6, p, label, div {
        color: white !important;
    }

    /* KPI box styling */
    div[data-testid="stMetric"] {
        background-color: #145052;
        padding: 15px;
        border-radius: 10px;
        text-align: center;
    }

    /* KPI value (BLACK) */
    div[data-testid="stMetricValue"] {
        color: black !important;
        font-size: 28px;
        font-weight: bold;
    }

    /* KPI label */
    div[data-testid="stMetricLabel"] {
        color: #2c3e50 !important;
        font-weight: bold;
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background-color: #17323d;
    }

    /* 🔥 INPUT BOX + BUTTON CUSTOMIZATION */

    /* Main input box background */
    div[data-baseweb="input"] > div {
        background-color: #0e1117 !important;
        color: white !important;
        border-radius: 8px;
    }

    /* Input text color */
    input {
        color: white !important;
    }

    /* +/- buttons (number input controls) */
    button[data-baseweb="button"] {
        background-color: #0e1117 !important;
        color: white !important;
        border: none;
    }

    /* Label color */
    label {
        color: #a3f7bf !important;
        font-weight: bold;
    }

    </style>
    """,
    unsafe_allow_html=True
)

# -------------------- HEADER --------------------
st.markdown(
    """
    <h1 style='text-align: center; color: #145A32;'>📊 PulseIQ Dashboard</h1>
    <p style='text-align: center; color: #1D8348;'>
    Real-Time Business Intelligence & Predictive Analytics
    </p>
    """,
    unsafe_allow_html=True
)

st.markdown("---")

# -------------------- LOAD DATA --------------------
df = pd.read_csv("data/cleaned_data.csv")
rfm = pd.read_csv("data/segmented_customers.csv", index_col=0)
forecast = pd.read_csv("data/revenue_forecast.csv")

df["Order Date"] = pd.to_datetime(df["Order Date"])

# -------------------- SIDEBAR FILTERS --------------------
st.sidebar.header("🔍 Filters")

category = st.sidebar.selectbox("Category", df["Category"].unique())
region = st.sidebar.selectbox("Region", df["Region"].unique())

filtered_df = df[
    (df["Category"] == category) &
    (df["Region"] == region)
]

# -------------------- KPI SECTION --------------------
st.markdown("## 📌 Key Metrics")

col1, col2, col3 = st.columns(3)

col1.metric("💰 Total Sales", f"{filtered_df['Sales'].sum():,.0f}")
col2.metric("📦 Orders", filtered_df["Order ID"].nunique())
col3.metric("👥 Customers", filtered_df["Customer ID"].nunique())

st.markdown("---")

# -------------------- SALES TREND --------------------
st.markdown("## 📈 Sales Trend")

sales_trend = filtered_df.groupby("Order Date")["Sales"].sum()
st.line_chart(sales_trend)

st.markdown("---")

# -------------------- CUSTOMER SEGMENTATION --------------------
st.markdown("## 👥 Customer Segments")

col1, col2 = st.columns(2)

# Table
col1.dataframe(rfm.groupby("Cluster").mean())

# Scatter plot (FIXED ERROR HERE)
fig, ax = plt.subplots()
ax.scatter(rfm["Frequency"], rfm["Monetary"], c=rfm["Cluster"])
ax.set_xlabel("Frequency")
ax.set_ylabel("Monetary")

col2.pyplot(fig)

st.markdown("---")

# -------------------- CHURN PREDICTION --------------------
st.markdown("## ⚠️ Churn Prediction")

col1, col2 = st.columns(2)

recency = col1.number_input("Recency")
frequency = col1.number_input("Frequency")

monetary = col2.number_input("Monetary")
cluster = col2.number_input("Cluster")

if st.button("Predict"):
    try:
        response = requests.post(
            "http://127.0.0.1:8000/predict",
            json={
                "Recency": recency,
                "Frequency": frequency,
                "Monetary": monetary,
                "Cluster": cluster
            }
        )

        result = response.json()

        if result["prediction"] == "Churn":
            st.error("⚠️ Customer likely to churn")
        else:
            st.success("✅ Customer will stay")

    except:
        st.warning("⚠️ API not running. Please start FastAPI server.")

st.markdown("---")

# -------------------- REVENUE FORECAST --------------------
st.markdown("## 🔮 Revenue Forecast")

st.line_chart(forecast)