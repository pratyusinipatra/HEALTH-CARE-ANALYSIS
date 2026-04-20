"""
╔══════════════════════════════════════════════════════════════════════╗
║         Healthcare Data Analytics Dashboard — app.py                ║
║  Run:  streamlit run app.py                                          ║
║  Requires:  cleaned_healthcare_data.csv  (full path configured)     ║
╚══════════════════════════════════════════════════════════════════════╝
"""

import warnings
warnings.filterwarnings("ignore")

import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import matplotlib.pyplot as plt
import seaborn as sns
import os

# ─────────────────────────────────────────────────────────────────────
# PAGE CONFIG  (must be the very first Streamlit call)
# ─────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Healthcare Analytics Dashboard",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────────────────────────────
# GLOBAL CSS — soft pastel / Power-BI-like aesthetic
# ─────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* ── Base & background ─────────────────────────────────────────── */
html, body, [class*="css"] {
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
}
.stApp {
    background: linear-gradient(135deg, #f0f4ff 0%, #faf0ff 50%, #f0fff4 100%);
}

/* ── Sidebar ────────────────────────────────────────────────────── */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #1a237e 0%, #283593 40%, #3949ab 100%);
    color: white;
}
[data-testid="stSidebar"] .stRadio label,
[data-testid="stSidebar"] .stSelectbox label,
[data-testid="stSidebar"] .stSlider label,
[data-testid="stSidebar"] .stMultiSelect label,
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span {
    color: white !important;
}
[data-testid="stSidebar"] .stRadio > div > label {
    color: #e8eaf6 !important;
    font-size: 15px;
}

/* ── Metric cards ───────────────────────────────────────────────── */
[data-testid="metric-container"] {
    background: white;
    border: 1px solid #e3e8f0;
    border-radius: 14px;
    padding: 18px 22px;
    box-shadow: 0 4px 15px rgba(26,35,126,0.08);
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}
[data-testid="metric-container"]:hover {
    transform: translateY(-3px);
    box-shadow: 0 8px 25px rgba(26,35,126,0.14);
}
[data-testid="metric-container"] [data-testid="stMetricLabel"] {
    font-size: 13px;
    font-weight: 600;
    color: #5c6bc0;
    text-transform: uppercase;
    letter-spacing: 0.05em;
}
[data-testid="metric-container"] [data-testid="stMetricValue"] {
    font-size: 28px;
    font-weight: 800;
    color: #1a237e;
}

/* ── Section headers ────────────────────────────────────────────── */
.section-header {
    background: linear-gradient(90deg, #1a237e, #5c6bc0);
    color: white;
    padding: 12px 24px;
    border-radius: 12px;
    font-size: 20px;
    font-weight: 700;
    margin: 24px 0 18px 0;
    letter-spacing: 0.03em;
}

/* ── Info / insight boxes ───────────────────────────────────────── */
.insight-box {
    background: white;
    border-left: 5px solid #5c6bc0;
    border-radius: 10px;
    padding: 14px 20px;
    margin: 8px 0;
    box-shadow: 0 2px 10px rgba(0,0,0,0.06);
    font-size: 14px;
    color: #37474f;
    line-height: 1.6;
}
.insight-box strong { color: #1a237e; }

/* ── Hero banner ────────────────────────────────────────────────── */
.hero-banner {
    background: linear-gradient(135deg, #1a237e 0%, #3949ab 50%, #5c6bc0 100%);
    color: white;
    border-radius: 18px;
    padding: 36px 40px;
    margin-bottom: 28px;
    box-shadow: 0 8px 32px rgba(26,35,126,0.25);
}
.hero-banner h1 { font-size: 36px; font-weight: 800; margin-bottom: 8px; }
.hero-banner p  { font-size: 16px; opacity: 0.88; max-width: 650px; line-height: 1.6; }

/* ── Dataframe ──────────────────────────────────────────────────── */
[data-testid="stDataFrame"] {
    border-radius: 12px;
    overflow: hidden;
    box-shadow: 0 2px 12px rgba(0,0,0,0.07);
}

/* ── Divider ────────────────────────────────────────────────────── */
hr { border: 1px solid #e3e8f0; margin: 24px 0; }

/* ── Plotly chart wrapper ───────────────────────────────────────── */
.js-plotly-plot { border-radius: 14px; }

/* ── Warning / success pills ────────────────────────────────────── */
.pill-green {
    display: inline-block;
    background: #e8f5e9;
    color: #2e7d32;
    border-radius: 20px;
    padding: 4px 14px;
    font-weight: 700;
    font-size: 13px;
}
.pill-red {
    display: inline-block;
    background: #ffebee;
    color: #c62828;
    border-radius: 20px;
    padding: 4px 14px;
    font-weight: 700;
    font-size: 13px;
}
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────
# CONSTANTS
# ─────────────────────────────────────────────────────────────────────
FILE_NAME = r"C:\Users\Acer\Downloads\files\cleaned_healthcare_data.csv"

PLOTLY_TEMPLATE = "plotly_white"
PRIMARY_COLOR   = "#3949ab"
ACCENT_COLORS   = px.colors.qualitative.Bold

# Colour palette for conditions / categories (9 conditions)
CONDITION_COLORS = {
    "Diabetes":     "#ef5350",
    "Hypertension": "#ab47bc",
    "Heart Disease":"#e53935",
    "COPD":         "#fb8c00",
    "Obesity":      "#f9a825",
    "Arthritis":    "#26a69a",
    "Asthma":       "#42a5f5",
    "Depression":   "#7e57c2",
    "Anxiety":      "#66bb6a",
}


# ─────────────────────────────────────────────────────────────────────
# DATA LOADING
# ─────────────────────────────────────────────────────────────────────
@st.cache_data(show_spinner=False)
def load_data(path: str) -> pd.DataFrame:
    """Load and lightly clean the CSV dataset."""
    df = pd.read_csv(path)
    # Ensure date column is datetime
    if "Last_Visit_Date" in df.columns:
        df["Last_Visit_Date"] = pd.to_datetime(df["Last_Visit_Date"], errors="coerce")
    # Friendly BMI category
    if "BMI" in df.columns:
        df["BMI_Category"] = pd.cut(
            df["BMI"],
            bins=[0, 18.5, 25, 30, 35, 100],
            labels=["Underweight", "Normal", "Overweight", "Obese I", "Obese II"],
        )
    return df


def get_filtered_df(df: pd.DataFrame, genders, age_range, conditions, insurances) -> pd.DataFrame:
    """Apply sidebar filters and return subset."""
    mask = (
        df["Gender"].isin(genders)
        & df["Age"].between(age_range[0], age_range[1])
    )
    if conditions:
        mask &= df["Primary_Condition"].isin(conditions)
    if insurances:
        mask &= df["Insurance_Type"].isin(insurances)
    return df[mask].copy()


# ─────────────────────────────────────────────────────────────────────
# HELPER: styled Plotly figure defaults
# ─────────────────────────────────────────────────────────────────────
def style_fig(fig: go.Figure, title: str = "", height: int = 420) -> go.Figure:
    fig.update_layout(
        title=dict(text=title, font=dict(size=16, color="#1a237e"), x=0.02),
        template=PLOTLY_TEMPLATE,
        height=height,
        margin=dict(l=20, r=20, t=50, b=20),
        paper_bgcolor="white",
        plot_bgcolor="white",
        font=dict(family="Segoe UI", color="#37474f"),
        legend=dict(
            bgcolor="rgba(255,255,255,0.9)",
            bordercolor="#e3e8f0",
            borderwidth=1,
        ),
    )
    fig.update_xaxes(showgrid=True, gridcolor="#f0f0f0", zeroline=False)
    fig.update_yaxes(showgrid=True, gridcolor="#f0f0f0", zeroline=False)
    return fig


def section(title: str):
    st.markdown(f'<div class="section-header">{title}</div>', unsafe_allow_html=True)


def insight(text: str):
    st.markdown(f'<div class="insight-box">{text}</div>', unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────
# PAGE RENDERERS
# ─────────────────────────────────────────────────────────────────────

# ── HOME ────────────────────────────────────────────────────────────
def page_home(df: pd.DataFrame, fdf: pd.DataFrame):
    st.markdown("""
    <div class="hero-banner">
        <h1>🏥 Healthcare Data Analytics Dashboard</h1>
        <p>
            An interactive, end-to-end analytics platform for exploring patient demographics,
            clinical conditions, billing trends, and preventive-care patterns.
            Use the sidebar filters to slice the data in real-time.
        </p>
    </div>
    """, unsafe_allow_html=True)

    # ── KPI row 1
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("👥 Total Patients",   f"{len(df):,}")
    c2.metric("🔍 Filtered Records", f"{len(fdf):,}",
              delta=f"{len(fdf)-len(df):,}" if len(fdf) != len(df) else None)
    c3.metric("📋 Total Columns",    len(df.columns))
    c4.metric("🦠 Conditions Tracked",
              df["Primary_Condition"].nunique())

    st.markdown("<br>", unsafe_allow_html=True)

    # ── KPI row 2
    c5, c6, c7, c8 = st.columns(4)
    c5.metric("📅 Avg Age",          f"{fdf['Age'].mean():.1f} yrs")
    c6.metric("⚖️ Avg BMI",          f"{fdf['BMI'].mean():.1f}")
    c7.metric("💵 Avg Billing",      f"${fdf['Avg_Billing_Amount'].mean():,.0f}")
    c8.metric("🏥 Avg Annual Visits",f"{fdf['Annual_Visits'].mean():.1f}")

    st.markdown("<br>", unsafe_allow_html=True)
    col_left, col_right = st.columns([1.1, 1])

    with col_left:
        # Gender donut
        gender_counts = fdf["Gender"].value_counts().reset_index()
        gender_counts.columns = ["Gender", "Count"]
        fig = px.pie(
            gender_counts, names="Gender", values="Count",
            hole=0.55,
            color_discrete_sequence=["#5c6bc0", "#ec407a"],
            title="Gender Distribution",
        )
        fig.update_traces(textposition="outside", textinfo="percent+label")
        st.plotly_chart(style_fig(fig, ""), use_container_width=True)

    with col_right:
        # Insurance donut
        ins_counts = fdf["Insurance_Type"].value_counts().reset_index()
        ins_counts.columns = ["Insurance_Type", "Count"]
        fig2 = px.pie(
            ins_counts, names="Insurance_Type", values="Count",
            hole=0.55,
            color_discrete_sequence=px.colors.qualitative.Pastel,
            title="Insurance Type Distribution",
        )
        fig2.update_traces(textposition="outside", textinfo="percent+label")
        st.plotly_chart(style_fig(fig2, ""), use_container_width=True)


# ── DATASET OVERVIEW ────────────────────────────────────────────────
def page_overview(df: pd.DataFrame, fdf: pd.DataFrame):
    section("📂 Dataset Overview")

    tab1, tab2, tab3 = st.tabs(["🗄️ Data Table", "📐 Column Info", "❓ Missing Values"])

    with tab1:
        st.caption(f"Showing {len(fdf):,} filtered rows · {len(fdf.columns)} columns")
        st.dataframe(
            fdf.reset_index(drop=True),
            use_container_width=True,
            height=440,
        )
        csv = fdf.to_csv(index=False).encode("utf-8")
        st.download_button(
            "⬇️ Download Filtered Data as CSV",
            csv,
            "filtered_healthcare_data.csv",
            "text/csv",
        )

    with tab2:
        dtype_df = pd.DataFrame({
            "Column":   df.columns.tolist(),
            "Data Type": df.dtypes.astype(str).tolist(),
            "Non-Null Count": df.notnull().sum().tolist(),
            "Unique Values": [df[c].nunique() for c in df.columns],
            "Sample Value": [str(df[c].dropna().iloc[0]) if len(df[c].dropna()) else "N/A"
                             for c in df.columns],
        })
        st.dataframe(dtype_df, use_container_width=True, height=520)

    with tab3:
        miss = df.isnull().sum().reset_index()
        miss.columns = ["Column", "Missing Count"]
        miss["Missing %"] = (miss["Missing Count"] / len(df) * 100).round(2)
        miss["Status"] = miss["Missing Count"].apply(
            lambda x: "✅ Complete" if x == 0 else f"⚠️ {x} missing"
        )
        st.dataframe(miss, use_container_width=True)

        if miss["Missing Count"].sum() > 0:
            fig = px.bar(
                miss[miss["Missing Count"] > 0],
                x="Column", y="Missing %",
                text="Missing %",
                color="Missing %",
                color_continuous_scale="Reds",
            )
            fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
            st.plotly_chart(style_fig(fig, "Missing Value % by Column"), use_container_width=True)
        else:
            st.success("🎉 No missing values found in the dataset!")


# ── EDA ─────────────────────────────────────────────────────────────
def page_eda(df: pd.DataFrame, fdf: pd.DataFrame):
    section("📊 Exploratory Data Analysis")

    # Summary stats
    st.subheader("🔢 Summary Statistics")
    num_cols = ["Age", "BMI", "Avg_Billing_Amount", "Annual_Visits",
                "Num_Chronic_Conditions", "Days_Since_Last_Visit", "Height_cm", "Weight_kg"]
    num_cols = [c for c in num_cols if c in fdf.columns]
    st.dataframe(
        fdf[num_cols].describe().T.round(2).style
            .background_gradient(cmap="Blues", subset=["mean", "50%"])
            .format("{:.2f}"),
        use_container_width=True,
    )

    st.markdown("<br>", unsafe_allow_html=True)

    # Distribution plots side-by-side
    col1, col2 = st.columns(2)

    with col1:
        fig = px.histogram(
            fdf, x="Age", nbins=30,
            color_discrete_sequence=[PRIMARY_COLOR],
            marginal="box",
        )
        fig.update_traces(marker_line_width=0.5, marker_line_color="white")
        st.plotly_chart(style_fig(fig, "Age Distribution"), use_container_width=True)

    with col2:
        fig = px.histogram(
            fdf, x="BMI", nbins=30,
            color_discrete_sequence=["#ab47bc"],
            marginal="box",
        )
        fig.update_traces(marker_line_width=0.5, marker_line_color="white")
        st.plotly_chart(style_fig(fig, "BMI Distribution"), use_container_width=True)

    col3, col4 = st.columns(2)

    with col3:
        fig = px.histogram(
            fdf, x="Avg_Billing_Amount", nbins=30,
            color_discrete_sequence=["#26a69a"],
            marginal="box",
        )
        st.plotly_chart(style_fig(fig, "Billing Amount Distribution"), use_container_width=True)

    with col4:
        fig = px.histogram(
            fdf, x="Annual_Visits", nbins=20,
            color_discrete_sequence=["#ef5350"],
            marginal="box",
        )
        st.plotly_chart(style_fig(fig, "Annual Visits Distribution"), use_container_width=True)

    # Count plots
    st.markdown("---")
    col5, col6 = st.columns(2)

    with col5:
        cond_count = (
            fdf["Primary_Condition"].value_counts()
            .reset_index(name="Count")
            .rename(columns={"index": "Condition"})
        )
        fig = px.bar(
            cond_count, x="Count", y="Condition",
            orientation="h",
            color="Condition",
            color_discrete_map=CONDITION_COLORS,
        )
        fig.update_layout(showlegend=False, yaxis={"categoryorder": "total ascending"})
        st.plotly_chart(style_fig(fig, "Patient Count by Primary Condition"), use_container_width=True)

    with col6:
        ins_count = (
            fdf["Insurance_Type"].value_counts()
            .reset_index(name="Count")
            .rename(columns={"index": "Type"})
        )
        fig = px.bar(
            ins_count, x="Type", y="Count",
            color="Type",
            color_discrete_sequence=px.colors.qualitative.Pastel,
            text="Count",
        )
        fig.update_traces(textposition="outside")
        fig.update_layout(showlegend=False)
        st.plotly_chart(style_fig(fig, "Patient Count by Insurance Type"), use_container_width=True)

    # BMI category breakdown
    st.markdown("---")
    bmi_cat = (
        fdf["BMI_Category"].value_counts()
        .reset_index(name="Count")
        .rename(columns={"index": "Category"})
    )
    fig = px.funnel(bmi_cat, x="Count", y="Category",
                    color_discrete_sequence=px.colors.sequential.Blues_r)
    st.plotly_chart(style_fig(fig, "BMI Category Breakdown", height=360), use_container_width=True)


# ── VISUALIZATIONS ──────────────────────────────────────────────────
def page_visualizations(df: pd.DataFrame, fdf: pd.DataFrame):
    section("📈 Visualizations")

    # 1. Box plot: Billing by Disease
    st.subheader("💵 Billing Amount by Primary Condition")
    fig = px.box(
        fdf.dropna(subset=["Primary_Condition"]),
        x="Primary_Condition", y="Avg_Billing_Amount",
        color="Primary_Condition",
        color_discrete_map=CONDITION_COLORS,
        points="outliers",
        notched=True,
    )
    fig.update_layout(showlegend=False,
                      xaxis_title="Condition",
                      yaxis_title="Avg Billing Amount ($)")
    st.plotly_chart(style_fig(fig, "", height=460), use_container_width=True)

    # 2. Scatter: BMI vs Billing
    st.subheader("🔵 BMI vs Avg Billing Amount")
    fig2 = px.scatter(
        fdf.dropna(subset=["Primary_Condition"]),
        x="BMI", y="Avg_Billing_Amount",
        color="Primary_Condition",
        size="Annual_Visits",
        hover_data=["Age", "Gender", "Insurance_Type"],
        color_discrete_map=CONDITION_COLORS,
        opacity=0.72,
        trendline="ols",
        trendline_scope="overall",
    )
    fig2.update_layout(xaxis_title="BMI", yaxis_title="Avg Billing Amount ($)")
    st.plotly_chart(style_fig(fig2, "", height=480), use_container_width=True)

    # 3. Correlation heatmap (seaborn inside st.pyplot)
    st.subheader("🔥 Correlation Heatmap")
    num_cols = ["Age", "BMI", "Avg_Billing_Amount", "Annual_Visits",
                "Num_Chronic_Conditions", "Days_Since_Last_Visit",
                "Height_cm", "Weight_kg", "Preventive_Care_Flag"]
    num_cols = [c for c in num_cols if c in fdf.columns]
    corr = fdf[num_cols].corr()

    fig_hm, ax = plt.subplots(figsize=(10, 7))
    mask = np.triu(np.ones_like(corr, dtype=bool))
    sns.heatmap(
        corr, mask=mask, annot=True, fmt=".2f",
        cmap="coolwarm", center=0,
        linewidths=0.5, linecolor="white",
        ax=ax,
        cbar_kws={"shrink": 0.8},
        annot_kws={"size": 9},
    )
    ax.set_title("Correlation Matrix", fontsize=14, fontweight="bold", color="#1a237e", pad=16)
    plt.tight_layout()
    st.pyplot(fig_hm)
    plt.close(fig_hm)

    st.markdown("---")
    col1, col2 = st.columns(2)

    # 4. Age by Gender violin
    with col1:
        fig3 = px.violin(
            fdf, x="Gender", y="Age",
            color="Gender",
            box=True, points="outliers",
            color_discrete_map={"Male": "#5c6bc0", "Female": "#ec407a"},
        )
        fig3.update_layout(showlegend=False)
        st.plotly_chart(style_fig(fig3, "Age Distribution by Gender"), use_container_width=True)

    # 5. Chronic conditions vs billing
    with col2:
        fig4 = px.scatter(
            fdf, x="Num_Chronic_Conditions", y="Avg_Billing_Amount",
            color="Gender",
            color_discrete_map={"Male": "#5c6bc0", "Female": "#ec407a"},
            size="Annual_Visits",
            trendline="ols",
            opacity=0.7,
        )
        fig4.update_layout(xaxis_title="# Chronic Conditions",
                           yaxis_title="Avg Billing Amount ($)")
        st.plotly_chart(style_fig(fig4, "Chronic Conditions vs Billing"), use_container_width=True)

    # 6. Billing trend over time
    st.markdown("---")
    st.subheader("📅 Monthly Avg Billing Trend")
    time_df = fdf.copy()
    time_df["YearMonth"] = time_df["Last_Visit_Date"].dt.to_period("M").astype(str)
    monthly = (
        time_df.groupby("YearMonth")["Avg_Billing_Amount"]
        .mean()
        .reset_index()
        .rename(columns={"Avg_Billing_Amount": "Avg_Billing"})
        .sort_values("YearMonth")
    )
    fig5 = px.area(
        monthly, x="YearMonth", y="Avg_Billing",
        color_discrete_sequence=[PRIMARY_COLOR],
        markers=True,
    )
    fig5.update_layout(xaxis_title="Month", yaxis_title="Avg Billing ($)")
    fig5.update_xaxes(tickangle=45)
    st.plotly_chart(style_fig(fig5, "", height=360), use_container_width=True)

    # 7. Stacked bar: Condition × Insurance
    st.markdown("---")
    st.subheader("🏥 Condition × Insurance Type")
    cond_ins = (
        fdf.dropna(subset=["Primary_Condition"])
        .groupby(["Primary_Condition", "Insurance_Type"])
        .size()
        .reset_index(name="Count")
    )
    fig6 = px.bar(
        cond_ins,
        x="Primary_Condition", y="Count",
        color="Insurance_Type",
        barmode="stack",
        color_discrete_sequence=px.colors.qualitative.Pastel,
    )
    fig6.update_layout(xaxis_title="Condition", yaxis_title="Patient Count")
    st.plotly_chart(style_fig(fig6, "", height=420), use_container_width=True)

    # 8. State-level avg billing map (bubble)
    st.markdown("---")
    st.subheader("🗺️ Avg Billing by State")
    state_df = (
        fdf.groupby("State")
        .agg(Avg_Billing=("Avg_Billing_Amount", "mean"),
             Patients=("Age", "count"))
        .reset_index()
        .sort_values("Avg_Billing", ascending=False)
    )
    fig7 = px.bar(
        state_df, x="State", y="Avg_Billing",
        color="Avg_Billing",
        color_continuous_scale="Blues",
        text=state_df["Avg_Billing"].apply(lambda x: f"${x:,.0f}"),
    )
    fig7.update_traces(textposition="outside")
    fig7.update_coloraxes(showscale=False)
    st.plotly_chart(style_fig(fig7, "", height=380), use_container_width=True)

    # 9. Preventive care flag
    st.markdown("---")
    st.subheader("💉 Preventive Care Uptake by Condition")
    prev_df = (
        fdf.dropna(subset=["Primary_Condition"])
        .groupby("Primary_Condition")["Preventive_Care_Flag"]
        .mean()
        .mul(100)
        .reset_index()
        .rename(columns={"Preventive_Care_Flag": "Preventive_Care_%"})
        .sort_values("Preventive_Care_%", ascending=False)
    )
    fig8 = px.bar(
        prev_df, x="Primary_Condition", y="Preventive_Care_%",
        color="Preventive_Care_%",
        color_continuous_scale="Teal",
        text=prev_df["Preventive_Care_%"].apply(lambda x: f"{x:.1f}%"),
    )
    fig8.update_traces(textposition="outside")
    fig8.update_coloraxes(showscale=False)
    fig8.update_layout(yaxis_title="Preventive Care Uptake (%)")
    st.plotly_chart(style_fig(fig8, "", height=380), use_container_width=True)


# ── INSIGHTS ────────────────────────────────────────────────────────
def page_insights(df: pd.DataFrame, fdf: pd.DataFrame):
    section("💡 Auto-Generated Insights & Summary")

    if len(fdf) == 0:
        st.warning("No data available for the current filter selection.")
        return

    # ── Compute key stats
    avg_age   = fdf["Age"].mean()
    age_mode  = int(fdf["Age"].mode().iloc[0]) if len(fdf) > 0 else 0
    dom_cond  = (fdf["Primary_Condition"].value_counts().idxmax()
                 if fdf["Primary_Condition"].notna().any() else "N/A")
    dom_ins   = fdf["Insurance_Type"].value_counts().idxmax()
    dom_gen   = fdf["Gender"].value_counts().idxmax()
    high_bill_cond = (
        fdf.dropna(subset=["Primary_Condition"])
        .groupby("Primary_Condition")["Avg_Billing_Amount"].mean()
        .idxmax()
    )
    low_bill_cond = (
        fdf.dropna(subset=["Primary_Condition"])
        .groupby("Primary_Condition")["Avg_Billing_Amount"].mean()
        .idxmin()
    )
    pct_obese = (fdf["BMI"] >= 30).mean() * 100
    pct_prev  = fdf["Preventive_Care_Flag"].mean() * 100
    avg_chronic = fdf["Num_Chronic_Conditions"].mean()
    high_visit_cond = (
        fdf.dropna(subset=["Primary_Condition"])
        .groupby("Primary_Condition")["Annual_Visits"].mean()
        .idxmax()
    )
    age_30_50_pct = fdf["Age"].between(30, 50).mean() * 100
    high_bill_ins = (
        fdf.groupby("Insurance_Type")["Avg_Billing_Amount"].mean().idxmax()
    )
    corr_bmi_bill = fdf[["BMI", "Avg_Billing_Amount"]].corr().iloc[0, 1]

    # ── Show insights
    col1, col2 = st.columns(2)

    with col1:
        insight(f"👥 <strong>Demographics:</strong> The dataset covers <strong>{len(fdf):,}</strong> patients. "
                f"<strong>{dom_gen}s</strong> form the largest gender group. "
                f"The average patient age is <strong>{avg_age:.1f} years</strong>.")

        insight(f"📊 <strong>Age Group:</strong> Approximately <strong>{age_30_50_pct:.1f}%</strong> of patients "
                f"fall within the 30–50 age bracket — the most prominent cohort in this dataset.")

        insight(f"🦠 <strong>Dominant Condition:</strong> <strong>{dom_cond}</strong> is the most prevalent "
                f"primary condition among the filtered population.")

        insight(f"💵 <strong>Billing Hotspot:</strong> Patients with <strong>{high_bill_cond}</strong> incur "
                f"the highest average billing costs, while <strong>{low_bill_cond}</strong> patients "
                f"tend to have the lowest average bills.")

        insight(f"🏥 <strong>Frequent Visitors:</strong> Patients with <strong>{high_visit_cond}</strong> "
                f"record the most annual hospital visits, signalling higher care intensity.")

    with col2:
        insight(f"🔖 <strong>Insurance Landscape:</strong> <strong>{dom_ins}</strong> is the most common "
                f"insurance type. <strong>{high_bill_ins}</strong> holders on average incur the "
                f"highest billing amounts.")

        insight(f"⚖️ <strong>Obesity Rate:</strong> <strong>{pct_obese:.1f}%</strong> of patients have a BMI ≥ 30, "
                f"indicating a significant overweight/obese population with downstream cost implications.")

        insight(f"💉 <strong>Preventive Care:</strong> Only <strong>{pct_prev:.1f}%</strong> of patients "
                f"received preventive care, highlighting a <strong>potential gap</strong> in proactive "
                f"health management.")

        insight(f"🔗 <strong>BMI–Billing Correlation:</strong> The correlation between BMI and billing amount "
                f"is <strong>{corr_bmi_bill:.3f}</strong> — "
                + ("a positive link suggesting higher BMI drives costs upward." if corr_bmi_bill > 0
                   else "a negative or negligible relationship in the current selection."))

        insight(f"🩺 <strong>Chronic Burden:</strong> Patients average <strong>{avg_chronic:.2f}</strong> "
                f"chronic conditions — multiple comorbidities remain common across the cohort.")

    # ── Summary radar chart
    st.markdown("---")
    st.subheader("📡 Condition Profile Radar")
    radar_df = (
        fdf.dropna(subset=["Primary_Condition"])
        .groupby("Primary_Condition")
        .agg(
            Avg_Age            = ("Age",                  "mean"),
            Avg_BMI            = ("BMI",                  "mean"),
            Avg_Billing        = ("Avg_Billing_Amount",   "mean"),
            Avg_Visits         = ("Annual_Visits",         "mean"),
            Avg_Chronic        = ("Num_Chronic_Conditions","mean"),
        )
        .reset_index()
    )
    # Normalise each column to 0-100
    for col in ["Avg_Age","Avg_BMI","Avg_Billing","Avg_Visits","Avg_Chronic"]:
        mn, mx = radar_df[col].min(), radar_df[col].max()
        radar_df[f"{col}_norm"] = ((radar_df[col] - mn) / (mx - mn + 1e-9)) * 100

    categories = ["Age", "BMI", "Billing", "Visits", "Chronic"]
    norm_cols   = ["Avg_Age_norm","Avg_BMI_norm","Avg_Billing_norm",
                   "Avg_Visits_norm","Avg_Chronic_norm"]

    fig = go.Figure()
    for _, row in radar_df.iterrows():
        vals = [row[c] for c in norm_cols]
        vals += [vals[0]]  # close polygon
        fig.add_trace(go.Scatterpolar(
            r=vals,
            theta=categories + [categories[0]],
            fill="toself",
            name=row["Primary_Condition"],
            opacity=0.6,
        ))
    fig.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
        showlegend=True,
        height=520,
        template=PLOTLY_TEMPLATE,
        margin=dict(l=40, r=40, t=40, b=40),
        paper_bgcolor="white",
    )
    st.plotly_chart(fig, use_container_width=True)

    # ── Downloadable insight report
    st.markdown("---")
    report_lines = [
        "Healthcare Data Analytics — Auto-Generated Insight Report",
        "=" * 60,
        f"Total Patients (filtered): {len(fdf):,}",
        f"Dominant Gender: {dom_gen}",
        f"Average Age: {avg_age:.1f} years",
        f"30–50 Age Group: {age_30_50_pct:.1f}%",
        f"Most Prevalent Condition: {dom_cond}",
        f"Highest Billing Condition: {high_bill_cond}",
        f"Lowest Billing Condition: {low_bill_cond}",
        f"Most Visited Condition: {high_visit_cond}",
        f"Dominant Insurance Type: {dom_ins}",
        f"Highest Billing Insurance: {high_bill_ins}",
        f"Obesity Rate (BMI >= 30): {pct_obese:.1f}%",
        f"Preventive Care Uptake: {pct_prev:.1f}%",
        f"Avg Chronic Conditions: {avg_chronic:.2f}",
        f"BMI–Billing Correlation: {corr_bmi_bill:.3f}",
    ]
    report_text = "\n".join(report_lines)
    st.download_button(
        "⬇️ Download Insight Report (.txt)",
        report_text.encode("utf-8"),
        "healthcare_insights.txt",
        "text/plain",
    )


# ─────────────────────────────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────────────────────────────
def build_sidebar(df: pd.DataFrame):
    with st.sidebar:
        st.markdown("## 🏥 Healthcare Analytics")
        st.markdown("---")

        page = st.radio(
            "📌 Navigate",
            ["🏠 Home",
             "📂 Dataset Overview",
             "📊 Data Analysis (EDA)",
             "📈 Visualizations",
             "💡 Insights / Summary"],
            label_visibility="collapsed",
        )

        st.markdown("---")
        st.markdown("### 🔧 Filters")

        # Gender
        genders = st.multiselect(
            "👤 Gender",
            options=df["Gender"].unique().tolist(),
            default=df["Gender"].unique().tolist(),
        )

        # Age range
        age_min, age_max = int(df["Age"].min()), int(df["Age"].max())
        age_range = st.slider(
            "📅 Age Range",
            min_value=age_min, max_value=age_max,
            value=(age_min, age_max),
        )

        # Condition
        conditions_opts = sorted(df["Primary_Condition"].dropna().unique().tolist())
        conditions = st.multiselect(
            "🦠 Primary Condition",
            options=conditions_opts,
            default=[],
            placeholder="All conditions",
        )

        # Insurance
        ins_opts = sorted(df["Insurance_Type"].unique().tolist())
        insurances = st.multiselect(
            "🔖 Insurance Type",
            options=ins_opts,
            default=[],
            placeholder="All types",
        )

        st.markdown("---")
        st.caption("💾 Data source: cleaned_healthcare_data.xlsx")
        st.caption(f"🗃️ {len(df):,} total records")

    return page, genders, age_range, conditions, insurances


# ─────────────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────────────
def main():
    # ── Load data
    if not os.path.exists(FILE_NAME):
        st.error(
            f"❌ File **{FILE_NAME}** not found.\n\n"
            "Please ensure the Excel file is in the same directory as `app.py` and re-run."
        )
        st.stop()

    with st.spinner("⏳ Loading healthcare data…"):
        df = load_data(FILE_NAME)

    # ── Sidebar & filters
    page, genders, age_range, conditions, insurances = build_sidebar(df)

    # Guard: at least one gender selected
    if not genders:
        st.warning("⚠️ Please select at least one gender in the sidebar.")
        st.stop()

    fdf = get_filtered_df(df, genders, age_range, conditions, insurances)

    if len(fdf) == 0:
        st.warning("⚠️ No records match the selected filters. Please adjust your selections.")
        st.stop()

    # ── Route pages
    if page == "🏠 Home":
        page_home(df, fdf)
    elif page == "📂 Dataset Overview":
        page_overview(df, fdf)
    elif page == "📊 Data Analysis (EDA)":
        page_eda(df, fdf)
    elif page == "📈 Visualizations":
        page_visualizations(df, fdf)
    elif page == "💡 Insights / Summary":
        page_insights(df, fdf)


if __name__ == "__main__":
    main()
