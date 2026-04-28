# Online Retail Analytics Capstone Project

## Business Problem
This UK-based online retailer operates across 40+ countries with thousands of SKUs. The business lacks visibility into:
- Which months/seasons drive peak revenue and why
- Which customer segments generate the most value
- Which international markets represent growth opportunities
- How to identify and retain at-risk high-value customers

**Primary Question:** How can the business optimize revenue through better understanding of seasonal patterns, customer behavior, and product performance?

---

## Project Structure

```
Capstone2/
├── data/
│   ├── raw/                    # Original dataset (do not modify)
│   │   └── online_retail_II.csv
│   └── processed/              # Cleaned and analysis-ready files
│       ├── online_retail_clean.csv
│       ├── online_retail_customers.csv
│       ├── rfm_segments.csv
│       ├── tableau_main.csv
│       ├── tableau_revenue_trends.csv
│       ├── tableau_product_performance.csv
│       └── tableau_rfm_customers.csv
├── notebooks/
│   ├── 02_cleaning.ipynb           # ETL pipeline
│   ├── 03_eda.ipynb                # Exploratory analysis
│   ├── 04_statistical_analysis.ipynb  # Stats + RFM + hypothesis testing
│   └── 05_final_load_prep.ipynb    # Tableau export preparation
├── tableau/
│   └── capstone_dashboard.twbx     # Tableau packaged workbook
├── docs/
│   └── data_dictionary.md
└── README.md
```

---

## Tools & Technologies
- **Python 3.9+** — pandas, numpy, matplotlib, seaborn, scipy, sklearn
- **Tableau Desktop** — 3 interactive dashboards (.twbx)
- **Dataset** — Online Retail II (UCI ML Repository, 2009–2011)

---

## Analytical Pipeline

### 1. ETL (02_cleaning.ipynb)
- Removed 9,288 cancellation invoices (prefix 'C')
- Dropped rows with missing Description and invalid Quantity/Price
- Removed non-product StockCodes (POST, D, M, etc.)
- Engineered: Revenue, Year, Month, Quarter, DayOfWeek, Hour, YearMonth, CountryGroup
- Flagged outliers using 3×IQR method (not removed — legitimate wholesale orders)

### 2. EDA (03_eda.ipynb)
Key questions answered:
- Monthly revenue trend with seasonal peaks
- Top 10 international markets
- Top 10 revenue-generating products
- Revenue by day of week and hour
- Order value distribution (basket size analysis)
- Monthly active customer trend

### 3. Statistical Analysis (04_statistical_analysis.ipynb)
- **Correlation analysis** — Quantity is the strongest revenue driver
- **RFM Segmentation** — 8 customer segments using quintile scoring
- **Hypothesis Test** — Mann-Whitney U: UK vs International order values (p < 0.05)
- **Linear Regression** — Order frequency significantly predicts customer lifetime value

### 4. KPIs Defined
- Total Revenue, Total Orders, Average Order Value
- Customer count, Avg orders per customer
- Champion % and At-Risk % of customer base
- Top international market

---

## Key Insights
1. Revenue peaks sharply in Q4 (Oct–Nov), driven by holiday gifting
2. UK accounts for ~85% of revenue — international markets are underpenetrated
3. Netherlands, EIRE, and Germany are the top 3 international markets
4. Top 20% of products generate ~80% of revenue (Pareto principle confirmed)
5. Champions segment (top RFM) generates disproportionate revenue despite small count
6. UK customers have statistically different order values than international customers (p < 0.05)
7. Order frequency is a significant predictor of customer lifetime value (R² > 0.5)
8. Peak transaction hours are 10am–2pm on weekdays

---

## Business Recommendations
1. **Launch Q4 inventory pre-positioning** by September to avoid stockouts during peak
2. **Invest in Netherlands and Germany** with localized campaigns — highest international revenue
3. **Protect Champions segment** with exclusive loyalty benefits — they drive outsized revenue
4. **Win-back At-Risk customers** with targeted email campaigns before they become Lost
5. **Increase average order value** through bundle promotions on top-20% products

---

## How to Run

```bash
# Install dependencies
pip install pandas numpy matplotlib seaborn scipy scikit-learn jupyter

# Run notebooks in order
jupyter notebook notebooks/02_cleaning.ipynb
jupyter notebook notebooks/03_eda.ipynb
jupyter notebook notebooks/04_statistical_analysis.ipynb
jupyter notebook notebooks/05_final_load_prep.ipynb
```

Then open Tableau Desktop and connect to `data/processed/tableau_main.csv`

---

## Dataset Source
UCI Machine Learning Repository — Online Retail II Dataset  
Transactions: Dec 2009 – Dec 2011 | UK-based non-store online retail
