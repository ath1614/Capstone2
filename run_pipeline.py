"""
Full Pipeline Runner
Runs: ETL → EDA → Statistical Analysis → Tableau Export
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')  # non-interactive backend
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
from scipy import stats
from scipy.stats import linregress
import warnings
import os

warnings.filterwarnings('ignore')

RAW   = 'data/raw/online_retail_II.csv'
PROC  = 'data/processed/'
os.makedirs(PROC, exist_ok=True)

plt.rcParams['figure.figsize'] = (12, 5)
plt.rcParams['axes.spines.top']   = False
plt.rcParams['axes.spines.right'] = False

# ─────────────────────────────────────────────
# STEP 1 — ETL / CLEANING
# ─────────────────────────────────────────────
print("\n========== STEP 1: ETL / CLEANING ==========")

df = pd.read_csv(RAW, encoding='utf-8', low_memory=False)
print(f"Raw rows: {len(df):,}  |  Columns: {df.shape[1]}")

# Fix dtypes
df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])
df['Customer ID'] = pd.to_numeric(df['Customer ID'], errors='coerce')

# Remove cancellations (Invoice starts with 'C')
before = len(df)
df = df[~df['Invoice'].astype(str).str.startswith('C')].copy()
print(f"Removed cancellations: {before - len(df):,} rows")

# Drop missing Description
df = df.dropna(subset=['Description'])

# Flag missing Customer ID (keep rows, just flag)
df['HasCustomerID'] = df['Customer ID'].notna()

# Remove invalid Quantity / Price
df = df[(df['Quantity'] > 0) & (df['Price'] > 0)]

# Remove non-product StockCodes
non_product = ['POST', 'D', 'M', 'BANK CHARGES', 'PADS', 'DOT', 'CRUK']
df = df[~df['StockCode'].astype(str).str.upper().isin(non_product)]
df = df[df['StockCode'].astype(str).str.match(r'^[0-9]')]

# Feature engineering
df['Revenue']     = df['Quantity'] * df['Price']
df['Year']        = df['InvoiceDate'].dt.year
df['Month']       = df['InvoiceDate'].dt.month
df['MonthName']   = df['InvoiceDate'].dt.strftime('%b')
df['Quarter']     = df['InvoiceDate'].dt.quarter
df['DayOfWeek']   = df['InvoiceDate'].dt.day_name()
df['Hour']        = df['InvoiceDate'].dt.hour
df['YearMonth']   = df['InvoiceDate'].dt.to_period('M').astype(str)

top_countries     = df['Country'].value_counts().head(10).index.tolist()
df['CountryGroup']= df['Country'].apply(lambda x: x if x in top_countries else 'Other')

# Outlier flags (3×IQR, not removed)
for col, flag in [('Quantity','IsQuantityOutlier'),('Revenue','IsRevenueOutlier')]:
    Q1, Q3 = df[col].quantile(0.25), df[col].quantile(0.75)
    df[flag] = df[col] > Q3 + 3*(Q3-Q1)

print(f"Clean rows: {len(df):,}")
print(f"Date range: {df['InvoiceDate'].min().date()} → {df['InvoiceDate'].max().date()}")
print(f"Total revenue: £{df['Revenue'].sum():,.0f}")

# Save
df.to_csv(PROC+'online_retail_clean.csv', index=False)
df_cust = df[df['HasCustomerID']].copy()
df_cust.to_csv(PROC+'online_retail_customers.csv', index=False)
print("✓ Saved: online_retail_clean.csv")
print("✓ Saved: online_retail_customers.csv")


# ─────────────────────────────────────────────
# STEP 2 — EDA PLOTS
# ─────────────────────────────────────────────
print("\n========== STEP 2: EDA PLOTS ==========")

# Plot 1 — Monthly Revenue Trend
monthly_rev = df.groupby('YearMonth')['Revenue'].sum().reset_index().sort_values('YearMonth')
fig, ax = plt.subplots()
ax.plot(range(len(monthly_rev)), monthly_rev['Revenue'], marker='o', linewidth=2, color='#2196F3')
ax.fill_between(range(len(monthly_rev)), monthly_rev['Revenue'], alpha=0.1, color='#2196F3')
ax.set_xticks(range(len(monthly_rev)))
ax.set_xticklabels(monthly_rev['YearMonth'], rotation=45, ha='right', fontsize=8)
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x,_: f'£{x/1000:.0f}K'))
ax.set_title('Monthly Revenue Trend', fontsize=14, fontweight='bold')
ax.set_ylabel('Revenue')
plt.tight_layout()
plt.savefig(PROC+'plot_monthly_revenue.png', dpi=150)
plt.close()
peak = monthly_rev.loc[monthly_rev['Revenue'].idxmax()]
print(f"✓ Monthly revenue plot saved  |  Peak: {peak['YearMonth']} £{peak['Revenue']:,.0f}")

# Plot 2 — Top 10 International Markets
country_rev = (df[df['Country']!='United Kingdom']
               .groupby('Country')['Revenue'].sum()
               .sort_values(ascending=False).head(10))
fig, ax = plt.subplots()
ax.barh(country_rev.index[::-1], country_rev.values[::-1], color='#4CAF50')
ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x,_: f'£{x/1000:.0f}K'))
ax.set_title('Top 10 International Markets by Revenue', fontsize=14, fontweight='bold')
plt.tight_layout()
plt.savefig(PROC+'plot_country_revenue.png', dpi=150)
plt.close()
print(f"✓ Country revenue plot saved  |  #1: {country_rev.index[0]}")

# Plot 3 — Top 10 Products
product_rev = df.groupby('Description')['Revenue'].sum().sort_values(ascending=False).head(10)
fig, ax = plt.subplots(figsize=(12,6))
ax.barh(product_rev.index[::-1], product_rev.values[::-1], color='#FF5722')
ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x,_: f'£{x/1000:.0f}K'))
ax.set_title('Top 10 Products by Revenue', fontsize=14, fontweight='bold')
plt.tight_layout()
plt.savefig(PROC+'plot_top_products.png', dpi=150)
plt.close()
print(f"✓ Top products plot saved")

# Plot 4 — Day of Week + Hour
day_order = ['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday']
day_rev   = df.groupby('DayOfWeek')['Revenue'].sum().reindex(day_order)
hour_rev  = df.groupby('Hour')['Revenue'].sum()
fig, (ax1,ax2) = plt.subplots(1,2,figsize=(14,5))
ax1.bar(day_rev.index, day_rev.values, color='#9C27B0')
ax1.set_title('Revenue by Day of Week', fontweight='bold')
ax1.tick_params(axis='x', rotation=30)
ax1.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x,_: f'£{x/1000:.0f}K'))
ax2.bar(hour_rev.index, hour_rev.values, color='#FF9800')
ax2.set_title('Revenue by Hour of Day', fontweight='bold')
ax2.set_xlabel('Hour')
ax2.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x,_: f'£{x/1000:.0f}K'))
plt.tight_layout()
plt.savefig(PROC+'plot_day_hour_revenue.png', dpi=150)
plt.close()
print(f"✓ Day/Hour plot saved")

# Plot 5 — Invoice Value Distribution
invoice_val = df.groupby('Invoice')['Revenue'].sum()
cap = invoice_val.quantile(0.99)
fig, ax = plt.subplots()
ax.hist(invoice_val[invoice_val<=cap], bins=60, color='#2196F3', edgecolor='white', alpha=0.8)
ax.axvline(invoice_val.median(), color='red',    linestyle='--', label=f'Median: £{invoice_val.median():.2f}')
ax.axvline(invoice_val.mean(),   color='orange', linestyle='--', label=f'Mean:   £{invoice_val.mean():.2f}')
ax.set_title('Distribution of Invoice Values (Order Size)', fontsize=14, fontweight='bold')
ax.set_xlabel('Invoice Value (£)')
ax.set_ylabel('Frequency')
ax.legend()
plt.tight_layout()
plt.savefig(PROC+'plot_invoice_distribution.png', dpi=150)
plt.close()
print(f"✓ Invoice distribution plot saved  |  Median: £{invoice_val.median():.2f}  Mean: £{invoice_val.mean():.2f}")

# Plot 6 — Monthly Active Customers
monthly_cust = (df_cust.groupby('YearMonth')['Customer ID']
                .nunique().reset_index().sort_values('YearMonth'))
fig, ax = plt.subplots()
ax.plot(range(len(monthly_cust)), monthly_cust['Customer ID'], marker='s', linewidth=2, color='#E91E63')
ax.set_xticks(range(len(monthly_cust)))
ax.set_xticklabels(monthly_cust['YearMonth'], rotation=45, ha='right', fontsize=8)
ax.set_title('Monthly Active Customers', fontsize=14, fontweight='bold')
ax.set_ylabel('Unique Customers')
plt.tight_layout()
plt.savefig(PROC+'plot_monthly_customers.png', dpi=150)
plt.close()
print(f"✓ Monthly customers plot saved")

# Plot 7 — UK vs International Pie
uk_rev   = df[df['Country']=='United Kingdom']['Revenue'].sum()
intl_rev = df[df['Country']!='United Kingdom']['Revenue'].sum()
total    = uk_rev + intl_rev
fig, ax = plt.subplots(figsize=(7,7))
ax.pie([uk_rev, intl_rev],
       labels=[f'United Kingdom\n£{uk_rev/1000:.0f}K ({uk_rev/total*100:.1f}%)',
               f'International\n£{intl_rev/1000:.0f}K ({intl_rev/total*100:.1f}%)'],
       colors=['#2196F3','#4CAF50'], startangle=90,
       wedgeprops={'edgecolor':'white','linewidth':2})
ax.set_title('Revenue Split: UK vs International', fontsize=14, fontweight='bold')
plt.tight_layout()
plt.savefig(PROC+'plot_uk_vs_intl.png', dpi=150)
plt.close()
print(f"✓ UK vs International pie saved  |  UK: {uk_rev/total*100:.1f}%")


# ─────────────────────────────────────────────
# STEP 3 — STATISTICAL ANALYSIS
# ─────────────────────────────────────────────
print("\n========== STEP 3: STATISTICAL ANALYSIS ==========")

# --- Correlation ---
inv_stats = df.groupby('Invoice').agg(
    TotalRevenue  =('Revenue','sum'),
    TotalQuantity =('Quantity','sum'),
    AvgPrice      =('Price','mean'),
    UniqueProducts=('StockCode','nunique')
).reset_index()
for col in ['TotalRevenue','TotalQuantity','AvgPrice']:
    inv_stats[col] = inv_stats[col].clip(upper=inv_stats[col].quantile(0.99))

corr = inv_stats[['TotalRevenue','TotalQuantity','AvgPrice','UniqueProducts']].corr()
fig, ax = plt.subplots(figsize=(8,6))
sns.heatmap(corr, annot=True, fmt='.3f', cmap='RdYlGn', center=0,
            square=True, linewidths=0.5, ax=ax)
ax.set_title('Correlation Matrix — Invoice-Level Metrics', fontsize=14, fontweight='bold')
plt.tight_layout()
plt.savefig(PROC+'plot_correlation_matrix.png', dpi=150)
plt.close()
print(f"✓ Correlation matrix saved")
print(f"  Revenue vs Quantity:  {corr.loc['TotalRevenue','TotalQuantity']:.3f}")
print(f"  Revenue vs AvgPrice:  {corr.loc['TotalRevenue','AvgPrice']:.3f}")

# --- RFM Segmentation ---
ref_date = df_cust['InvoiceDate'].max() + pd.Timedelta(days=1)
rfm = df_cust.groupby('Customer ID').agg(
    Recency  =('InvoiceDate', lambda x: (ref_date - x.max()).days),
    Frequency=('Invoice','nunique'),
    Monetary =('Revenue','sum')
).reset_index()

rfm['R_Score'] = pd.qcut(rfm['Recency'], q=5, labels=[5,4,3,2,1]).astype(int)
rfm['F_Score'] = pd.qcut(rfm['Frequency'].rank(method='first'), q=5, labels=[1,2,3,4,5]).astype(int)
rfm['M_Score'] = pd.qcut(rfm['Monetary'].rank(method='first'),  q=5, labels=[1,2,3,4,5]).astype(int)
rfm['RFM_Score'] = rfm['R_Score'].astype(str)+rfm['F_Score'].astype(str)+rfm['M_Score'].astype(str)
rfm['RFM_Total'] = rfm['R_Score']+rfm['F_Score']+rfm['M_Score']

def segment(row):
    r,f,m = row['R_Score'],row['F_Score'],row['M_Score']
    if r>=4 and f>=4 and m>=4: return 'Champions'
    if r>=3 and f>=3 and m>=3: return 'Loyal Customers'
    if r>=4 and f<=2:           return 'New Customers'
    if r>=3 and f>=2 and m>=2: return 'Potential Loyalists'
    if r<=2 and f>=3 and m>=3: return 'At Risk'
    if r==1 and f>=4 and m>=4: return 'Cannot Lose Them'
    if r<=2 and f<=2:           return 'Lost'
    return 'Needs Attention'

rfm['Segment'] = rfm.apply(segment, axis=1)
rfm.to_csv(PROC+'rfm_segments.csv', index=False)

seg_summary = rfm.groupby('Segment').agg(
    Count=('Customer ID','count'),
    AvgRecency=('Recency','mean'),
    AvgFrequency=('Frequency','mean'),
    AvgMonetary=('Monetary','mean'),
    TotalRevenue=('Monetary','sum')
).round(1).sort_values('TotalRevenue', ascending=False)
print(f"✓ RFM segmentation complete")
print(seg_summary.to_string())

# RFM plots
fig,(ax1,ax2) = plt.subplots(1,2,figsize=(14,6))
seg_counts = rfm['Segment'].value_counts()
colors = ['#4CAF50','#2196F3','#FF9800','#9C27B0','#F44336','#00BCD4','#FF5722','#607D8B']
ax1.pie(seg_counts.values, labels=seg_counts.index, autopct='%1.1f%%',
        colors=colors[:len(seg_counts)], startangle=90)
ax1.set_title('Customer Segments by Count', fontweight='bold')
seg_rev = rfm.groupby('Segment')['Monetary'].sum().sort_values()
ax2.barh(seg_rev.index, seg_rev.values, color='#2196F3')
ax2.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x,_: f'£{x/1000:.0f}K'))
ax2.set_title('Revenue by Customer Segment', fontweight='bold')
plt.tight_layout()
plt.savefig(PROC+'plot_rfm_segments.png', dpi=150)
plt.close()
print(f"✓ RFM segment plots saved")

# --- Hypothesis Test: UK vs International order values ---
inv_country = df_cust.groupby(['Invoice','Country'])['Revenue'].sum().reset_index()
uk_orders   = inv_country[inv_country['Country']=='United Kingdom']['Revenue']
intl_orders = inv_country[inv_country['Country']!='United Kingdom']['Revenue']

stat, p_value = stats.mannwhitneyu(uk_orders, intl_orders, alternative='two-sided')
print(f"\n✓ Hypothesis Test (Mann-Whitney U)")
print(f"  UK median order:    £{uk_orders.median():.2f}")
print(f"  Intl median order:  £{intl_orders.median():.2f}")
print(f"  p-value: {p_value:.6f}  →  {'REJECT H₀ — significant difference' if p_value<0.05 else 'FAIL TO REJECT H₀'}")

fig, ax = plt.subplots()
cap = max(uk_orders.quantile(0.95), intl_orders.quantile(0.95))
ax.hist(uk_orders.clip(upper=cap),   bins=50, alpha=0.6, label=f'UK (n={len(uk_orders):,})',   color='#2196F3')
ax.hist(intl_orders.clip(upper=cap), bins=50, alpha=0.6, label=f'Intl (n={len(intl_orders):,})', color='#FF5722')
ax.axvline(uk_orders.median(),   color='#2196F3', linestyle='--', linewidth=2)
ax.axvline(intl_orders.median(), color='#FF5722', linestyle='--', linewidth=2)
ax.set_title(f'Order Value: UK vs International  (p={p_value:.4f})', fontweight='bold')
ax.set_xlabel('Order Value (£)')
ax.legend()
plt.tight_layout()
plt.savefig(PROC+'plot_hypothesis_test.png', dpi=150)
plt.close()
print(f"✓ Hypothesis test plot saved")

# --- Regression: Frequency → Monetary ---
rfm_m = rfm[rfm['Monetary'] < rfm['Monetary'].quantile(0.99)].copy()
slope, intercept, r_val, p_reg, _ = linregress(rfm_m['Frequency'], rfm_m['Monetary'])
print(f"\n✓ Regression: Frequency → CLV")
print(f"  Slope: £{slope:.2f} per additional order")
print(f"  R²: {r_val**2:.4f}  p-value: {p_reg:.6f}")

fig, ax = plt.subplots()
ax.scatter(rfm_m['Frequency'], rfm_m['Monetary'], alpha=0.3, s=10, color='#2196F3')
x_line = np.linspace(rfm_m['Frequency'].min(), rfm_m['Frequency'].max(), 100)
ax.plot(x_line, slope*x_line+intercept, color='red', linewidth=2,
        label=f'y={slope:.1f}x+{intercept:.0f}  R²={r_val**2:.3f}')
ax.set_title('Regression: Order Frequency vs Customer Lifetime Value', fontweight='bold')
ax.set_xlabel('Order Frequency')
ax.set_ylabel('Total Monetary Value (£)')
ax.legend()
plt.tight_layout()
plt.savefig(PROC+'plot_regression.png', dpi=150)
plt.close()
print(f"✓ Regression plot saved")


# ─────────────────────────────────────────────
# STEP 4 — TABLEAU EXPORT FILES
# ─────────────────────────────────────────────
print("\n========== STEP 4: TABLEAU EXPORT ==========")

# File 1 — Revenue Trends
rev_trends = df.groupby(['YearMonth','Year','Month','Quarter','CountryGroup']).agg(
    Revenue=('Revenue','sum'),
    Orders =('Invoice','nunique'),
    Quantity=('Quantity','sum')
).reset_index().sort_values(['YearMonth','CountryGroup'])
rev_trends.to_csv(PROC+'tableau_revenue_trends.csv', index=False)
print(f"✓ tableau_revenue_trends.csv  ({len(rev_trends):,} rows)")

# File 2 — Product Performance
prod_perf = df.groupby(['StockCode','Description']).agg(
    TotalRevenue    =('Revenue','sum'),
    TotalQuantity   =('Quantity','sum'),
    TotalOrders     =('Invoice','nunique'),
    AvgPrice        =('Price','mean'),
    UniqueCustomers =('Customer ID','nunique')
).reset_index()
prod_perf['RevenueRank']  = prod_perf['TotalRevenue'].rank(ascending=False).astype(int)
prod_perf['QuantityRank'] = prod_perf['TotalQuantity'].rank(ascending=False).astype(int)
top20_thresh = prod_perf['TotalRevenue'].quantile(0.80)
prod_perf['IsTop20Pct'] = prod_perf['TotalRevenue'] >= top20_thresh
prod_perf = prod_perf.sort_values('TotalRevenue', ascending=False)
prod_perf.to_csv(PROC+'tableau_product_performance.csv', index=False)
print(f"✓ tableau_product_performance.csv  ({len(prod_perf):,} products)")

# File 3 — RFM Customers
cust_country = (df_cust.groupby('Customer ID')['Country']
                .agg(lambda x: x.value_counts().index[0])
                .reset_index())
cust_country.columns = ['Customer ID','PrimaryCountry']
rfm_tab = rfm.merge(cust_country, on='Customer ID', how='left')
seg_colors = {
    'Champions':'#4CAF50','Loyal Customers':'#2196F3',
    'Potential Loyalists':'#00BCD4','New Customers':'#8BC34A',
    'Needs Attention':'#FF9800','At Risk':'#FF5722',
    'Cannot Lose Them':'#F44336','Lost':'#9E9E9E'
}
rfm_tab['SegmentColor'] = rfm_tab['Segment'].map(seg_colors)
rfm_tab.to_csv(PROC+'tableau_rfm_customers.csv', index=False)
print(f"✓ tableau_rfm_customers.csv  ({len(rfm_tab):,} customers)")

# File 4 — Main Tableau file
tableau_main = df[[
    'Invoice','StockCode','Description','Quantity','InvoiceDate',
    'Price','Customer ID','Country','Revenue','Year','Month',
    'MonthName','Quarter','DayOfWeek','Hour','YearMonth','CountryGroup'
]].copy()
tableau_main['InvoiceDate'] = tableau_main['InvoiceDate'].dt.strftime('%Y-%m-%d %H:%M:%S')
tableau_main.to_csv(PROC+'tableau_main.csv', index=False)
print(f"✓ tableau_main.csv  ({len(tableau_main):,} rows)")

# KPIs
kpis = {
    'Total Revenue':            f"£{df['Revenue'].sum():,.0f}",
    'Total Orders':             f"{df['Invoice'].nunique():,}",
    'Unique Customers':         f"{df_cust['Customer ID'].nunique():,}",
    'Avg Order Value':          f"£{df.groupby('Invoice')['Revenue'].sum().mean():.2f}",
    'Avg Orders per Customer':  f"{df_cust.groupby('Customer ID')['Invoice'].nunique().mean():.1f}",
    'Top International Market': country_rev.index[0],
    'Champion %':               f"{(rfm['Segment']=='Champions').sum()/len(rfm)*100:.1f}%",
    'At-Risk %':                f"{(rfm['Segment']=='At Risk').sum()/len(rfm)*100:.1f}%",
}
pd.DataFrame(list(kpis.items()), columns=['KPI','Value']).to_csv(PROC+'kpis.csv', index=False)

print("\n========== ALL DONE ==========")
print("\nKEY BUSINESS KPIs:")
for k,v in kpis.items():
    print(f"  {k:35s}: {v}")

print("\nFiles in data/processed/:")
for f in sorted(os.listdir(PROC)):
    size = os.path.getsize(PROC+f)/1024
    print(f"  {f:50s} {size:8.1f} KB")
