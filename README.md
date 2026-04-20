# 🏥 Healthcare Data Analytics Dashboard

A production-grade **Streamlit** web app for exploring patient health data with
interactive charts, filters, and auto-generated insights.

---

## 📁 Project Structure

```
.
├── app.py                        ← Main Streamlit application
├── requirements.txt              ← Python dependencies
└── cleaned_healthcare_data.xlsx  ← Your Excel dataset (copy here)
```

> ⚠️ **Important:** Rename your Excel file to `cleaned_healthcare_data.xlsx`
> and place it in the **same folder** as `app.py`.

---

## 🚀 Quick Start

### 1. Create a virtual environment (recommended)
```bash
python -m venv venv
source venv/bin/activate        # macOS / Linux
venv\Scripts\activate           # Windows
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the app
```bash
streamlit run app.py
```

The dashboard opens automatically at **http://localhost:8501**

---

## 🗺️ Dashboard Pages

| Page | Description |
|------|-------------|
| 🏠 **Home** | KPI cards, gender & insurance donut charts |
| 📂 **Dataset Overview** | Data table, column types, missing values |
| 📊 **Data Analysis (EDA)** | Summary stats, histograms, count plots |
| 📈 **Visualizations** | Box plots, scatter, heatmap, area chart, radar |
| 💡 **Insights / Summary** | Auto-generated text insights + downloadable report |

---

## 🔧 Sidebar Filters (real-time)

- **Gender** – Male / Female
- **Age Range** – Slider from min to max
- **Primary Condition** – Multi-select (all 9 conditions)
- **Insurance Type** – Multi-select (Private, Medicare, Medicaid, Self-Pay)

All charts and metrics update instantly when filters change.

---

## 📦 Tech Stack

- **Streamlit** — UI framework
- **Pandas** — Data loading & manipulation
- **Plotly Express / Graph Objects** — Interactive charts
- **Seaborn + Matplotlib** — Correlation heatmap
- **NumPy** — Numerical computations

---

## 🎨 Design Highlights

- Power-BI–inspired pastel gradient background
- Deep indigo sidebar with white text
- Hover-animated metric cards
- Colour-coded condition palette
- Radar chart for multi-dimension condition comparison
- One-click CSV & insight-report downloads
