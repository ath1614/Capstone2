# 📊 Tableau Dashboard Guide
### Online Retail Analytics Capstone — Step-by-Step for Anyone

---

## ✅ BEFORE YOU START — REQUIREMENTS

| Requirement | Details |
|-------------|---------|
| Software | Tableau Desktop (any version 2020+) |
| Data files | All files inside `data/processed/` folder |
| Time needed | ~45 minutes to build all 3 dashboards |

---

## 📁 STEP 0: RUN THE PYTHON PIPELINE FIRST

Before opening Tableau, you must generate the data files.

```bash
# 1. Install dependencies
pip install pandas numpy matplotlib seaborn scipy scikit-learn

# 2. Run the pipeline (generates all CSV files automatically)
python3 run_pipeline.py
```

After running, confirm these files exist in `data/processed/`:
- `tableau_main.csv`
- `tableau_revenue_trends.csv`
- `tableau_product_performance.csv`
- `tableau_rfm_customers.csv`
- `rfm_segments.csv`
- `kpis.csv`

---

## 🔌 STEP 1: CONNECT DATA IN TABLEAU

### Open Tableau Desktop
1. Launch **Tableau Desktop**
2. On the start screen, look at the **left panel** under **"Connect"**
3. Under **"To a File"**, click **"Text file"**
4. Navigate to your project folder → `data/processed/`
5. Select **`tableau_main.csv`** → click **Open**
6. You land on the **Data Source** screen — you'll see a preview table
7. At the bottom, click the orange **"Sheet 1"** tab to start building

---

## 📈 DASHBOARD 1: REVENUE OVERVIEW

> **Business Question:** When do we make money, where is it coming from, and is it growing?

---

### SHEET 1: Monthly Revenue Trend (Line Chart)

| Step | Action |
|------|--------|
| 1 | In the **Data pane** (left side), find **`YearMonth`** (blue pill under Dimensions) |
| 2 | **Drag** `YearMonth` → drop on **"Columns"** shelf (top of canvas) |
| 3 | Click the dropdown on `YEAR(YearMonth)` in Columns → hover **"YearMonth"** → select **"YearMonth"** |
| 4 | Find **`Revenue`** (green pill under Measures) |
| 5 | **Drag** `Revenue` → drop on **"Rows"** shelf → line chart appears |
| 6 | Find **`CountryGroup`** (blue pill) → **Drag** to **"Color"** on the Marks card |
| 7 | Right-click Y-axis numbers → **Format** → **Numbers** → **Currency (Custom)** → Units: **Thousands (K)** |
| 8 | Right-click "Sheet 1" tab at bottom → **Rename Sheet** → type **`Revenue Trend`** |

---

### SHEET 2: Top 10 International Markets (Bar Chart)

| Step | Action |
|------|--------|
| 1 | Click **new sheet icon** (blank page icon at bottom) |
| 2 | **Drag** `Country` (blue) → **"Rows"** shelf |
| 3 | **Drag** `Revenue` (green) → **"Columns"** shelf → horizontal bars appear |
| 4 | **Drag** `Country` → **"Filters"** card → dialog opens → click **"All"** → **uncheck "United Kingdom"** → click **OK** |
| 5 | Click dropdown on `Country` in Filters card → **"Edit Filter"** → click **"Top"** tab → **"By field: Top 10 by Revenue Sum"** → **OK** |
| 6 | Click the **sort descending** icon in toolbar (bars with arrow pointing down) |
| 7 | Right-click X-axis numbers → **Format** → **Currency (Custom)** → **Thousands (K)** |
| 8 | Rename sheet: **`Top Markets`** |

---

### SHEETS 3–6: KPI Tiles (Big Numbers)

> You need 4 KPI tiles: Total Revenue, Total Orders, Unique Customers, Avg Order Value

#### KPI Tile 1 — Total Revenue

| Step | Action |
|------|--------|
| 1 | Click **new sheet icon** → new blank sheet opens |
| 2 | **Drag** `Revenue` (green) → drop in the **center of the blank canvas** |
| 3 | In the **Marks card** (left side), click the dropdown that says **"Automatic"** → select **"Text"** |
| 4 | In the Marks card, click **"Text"** label → small dialog opens → drag `SUM(Revenue)` into the white box → click **OK** |
| 5 | Right-click the number on canvas → **Format** → **Numbers** → **Currency (Custom)** → **Thousands (K)** → **0 decimal places** |
| 6 | Right-click the sheet title "Sheet 3" at top of canvas → **Edit Title** → type **`Total Revenue`** → font size **24** → **Bold** → **OK** |
| 7 | Rename sheet tab: **`KPI Revenue`** |

#### KPI Tile 2 — Total Orders

| Step | Action |
|------|--------|
| 1 | New sheet |
| 2 | **Drag** `Invoice` (blue, Dimensions) → center of canvas |
| 3 | Marks card dropdown → **"Text"** |
| 4 | Marks card → **"Text"** → drag `CNTD(Invoice)` into box → **OK** |
| 5 | Right-click number → **Format** → **Number (Standard)** → **0 decimal places** |
| 6 | Edit title → **`Total Orders`** → size **24** → Bold |
| 7 | Rename sheet: **`KPI Orders`** |

#### KPI Tile 3 — Unique Customers

| Step | Action |
|------|--------|
| 1 | New sheet |
| 2 | **Drag** `Customer ID` (blue) → center of canvas |
| 3 | Marks card dropdown → **"Text"** |
| 4 | Marks card → **"Text"** → drag `CNTD(Customer ID)` into box → **OK** |
| 5 | Right-click number → **Format** → **Number (Standard)** → **0 decimal places** |
| 6 | Edit title → **`Unique Customers`** → size **24** → Bold |
| 7 | Rename sheet: **`KPI Customers`** |

#### KPI Tile 4 — Average Order Value

| Step | Action |
|------|--------|
| 1 | New sheet |
| 2 | Top menu: **Analysis → Create Calculated Field** |
| 3 | Name: **`Avg Order Value`** |
| 4 | Formula: `SUM([Revenue]) / COUNTD([Invoice])` → click **OK** |
| 5 | **Drag** new `Avg Order Value` (green) → center of canvas |
| 6 | Marks card dropdown → **"Text"** |
| 7 | Marks card → **"Text"** → drag field into box → **OK** |
| 8 | Right-click number → **Format** → **Currency (Custom)** → **2 decimal places** |
| 9 | Edit title → **`Avg Order Value`** → size **24** → Bold |
| 10 | Rename sheet: **`KPI Avg Order`** |

---

### BUILD DASHBOARD 1

| Step | Action |
|------|--------|
| 1 | Click the **dashboard icon** at bottom (looks like 4 small squares) |
| 2 | Left panel → **Size** → keep **"Automatic"** |
| 3 | **Drag `KPI Revenue`** from left panel → top-left of canvas |
| 4 | **Drag `KPI Orders`** → right of KPI Revenue (blue line appears between them) |
| 5 | **Drag `KPI Customers`** → right of KPI Orders |
| 6 | **Drag `KPI Avg Order`** → right of KPI Customers |
| 7 | **Drag `Revenue Trend`** → below the 4 KPI tiles (full width) |
| 8 | **Drag `Top Markets`** → below Revenue Trend (full width) |
| 9 | For each KPI tile: click it → click **▼ arrow** (top-right of tile) → **"Hide Title"** |
| 10 | Remove any floating legends: click legend → **▼ arrow** → **"Remove from Dashboard"** |
| 11 | Top menu: **Dashboard → Show Dashboard Title** → double-click title → type **`Revenue Overview`** → Bold size 18 |
| 12 | Add filter action: **Dashboard → Actions → Add Action → Filter** → Source: `Revenue Trend` → Target: `Top Markets` → Run on: **Select** → **OK** |
| 13 | Right-click "Dashboard 1" tab → **Rename** → **`Revenue Overview`** |

---

## 🛍️ DASHBOARD 2: PRODUCT PERFORMANCE

> **Business Question:** Which products drive revenue and which are dead weight?

### Connect Second Data Source

| Step | Action |
|------|--------|
| 1 | Top menu: **Data → New Data Source** |
| 2 | **"Text file"** → select **`tableau_product_performance.csv`** → **Open** |
| 3 | Click **Sheet 1** at bottom (or new sheet icon) |

---

### SHEET 7: Top 15 Products (Bar Chart)

| Step | Action |
|------|--------|
| 1 | New sheet (make sure data source is `tableau_product_performance`) |
| 2 | **Drag** `Description` (blue) → **"Rows"** |
| 3 | **Drag** `TotalRevenue` (green) → **"Columns"** |
| 4 | **Drag** `Description` → **"Filters"** → **"Top"** tab → **Top 15 by TotalRevenue Sum** → **OK** |
| 5 | Click sort descending icon in toolbar |
| 6 | **Drag** `IsTop20Pct` (blue) → **"Color"** on Marks card |
| 7 | Right-click X-axis → **Format** → **Currency (Custom)** → **Thousands (K)** |
| 8 | Rename sheet: **`Top Products`** |

---

### SHEET 8: Price vs Volume Bubble Chart (Scatter)

| Step | Action |
|------|--------|
| 1 | New sheet |
| 2 | **Drag** `AvgPrice` (green) → **"Columns"** |
| 3 | **Drag** `TotalQuantity` (green) → **"Rows"** |
| 4 | **Drag** `TotalRevenue` (green) → **"Size"** on Marks card (bubbles appear!) |
| 5 | **Drag** `IsTop20Pct` (blue) → **"Color"** on Marks card |
| 6 | **Drag** `Description` (blue) → **"Tooltip"** on Marks card |
| 7 | Rename sheet: **`Price vs Volume`** |

---

### BUILD DASHBOARD 2

| Step | Action |
|------|--------|
| 1 | New dashboard icon (4 squares) |
| 2 | **Drag `Top Products`** → left half of canvas |
| 3 | **Drag `Price vs Volume`** → right half of canvas |
| 4 | Top menu: **Dashboard → Show Dashboard Title** → type **`Product Performance`** → Bold size 18 |
| 5 | Add filter: **Dashboard → Actions → Add Action → Filter** → Source: `Top Products` → Target: `Price vs Volume` → **OK** |
| 6 | Rename tab: **`Product Analysis`** |

---

## 👥 DASHBOARD 3: CUSTOMER INTELLIGENCE (RFM)

> **Business Question:** Who are our best customers and who is about to leave?

### Connect Third Data Source

| Step | Action |
|------|--------|
| 1 | Top menu: **Data → New Data Source** |
| 2 | **"Text file"** → select **`tableau_rfm_customers.csv`** → **Open** |
| 3 | New sheet |

---

### SHEET 9: Customer Segment Pie Chart

| Step | Action |
|------|--------|
| 1 | New sheet (data source: `tableau_rfm_customers`) |
| 2 | **Drag** `Segment` (blue) → **"Columns"** |
| 3 | **Drag** `Customer ID` (blue) → **"Rows"** → right-click → **Measure → Count (Distinct)** |
| 4 | In top-right corner, click **"Show Me"** panel → select **Pie chart** icon |
| 5 | **Drag** `Segment` → **"Color"** on Marks card |
| 6 | **Drag** `Segment` → **"Label"** on Marks card |
| 7 | Rename sheet: **`Segment Pie`** |

---

### SHEET 10: Revenue by Segment (Bar Chart)

| Step | Action |
|------|--------|
| 1 | New sheet |
| 2 | **Drag** `Segment` (blue) → **"Rows"** |
| 3 | **Drag** `Monetary` (green) → **"Columns"** |
| 4 | **Drag** `Segment` → **"Color"** on Marks card |
| 5 | Click sort descending icon |
| 6 | Right-click X-axis → **Format** → **Currency (Custom)** → **Thousands (K)** |
| 7 | Rename sheet: **`Segment Revenue`** |

---

### SHEET 11: RFM Scatter Plot

| Step | Action |
|------|--------|
| 1 | New sheet |
| 2 | **Drag** `Frequency` (green) → **"Columns"** |
| 3 | **Drag** `Monetary` (green) → **"Rows"** |
| 4 | **Drag** `Segment` (blue) → **"Color"** on Marks card |
| 5 | **Drag** `Rfm Total` (green) → **"Size"** on Marks card |
| 6 | **Drag** `Customer ID` (blue) → **"Detail"** on Marks card (shows individual dots) |
| 7 | **Drag** `Segment` → **"Tooltip"** on Marks card |
| 8 | Rename sheet: **`RFM Scatter`** |

---

### BUILD DASHBOARD 3

| Step | Action |
|------|--------|
| 1 | New dashboard icon |
| 2 | **Drag `Segment Pie`** → top-left of canvas |
| 3 | **Drag `Segment Revenue`** → top-right of canvas |
| 4 | **Drag `RFM Scatter`** → bottom (full width) |
| 5 | Top menu: **Dashboard → Show Dashboard Title** → type **`Customer Intelligence`** → Bold size 18 |
| 6 | Add filter: **Dashboard → Actions → Add Action → Filter** → Source: `Segment Pie` → Target: `Segment Revenue` AND `RFM Scatter` → **OK** |
| 7 | Rename tab: **`Customer Intelligence`** |

---

## 💾 STEP FINAL: SAVE AS .TWBX (PACKAGED WORKBOOK)

> A `.twbx` file bundles your dashboards AND all data into one file. Anyone can open it without needing the CSV files.

| Step | Action |
|------|--------|
| 1 | Top menu: **File → Export Packaged Workbook** |
| 2 | Navigate to your project folder → **`tableau/`** subfolder |
| 3 | File name: **`capstone_dashboard`** |
| 4 | Make sure file type shows **`.twbx`** |
| 5 | Click **Save** |

✅ Done! Share the `tableau/capstone_dashboard.twbx` file with anyone.

---

## 🎨 DESIGN TIPS FOR A BEAUTIFUL DASHBOARD

| Tip | How To |
|-----|--------|
| Consistent colors | Use same color for same segment across all dashboards |
| Remove gridlines | Format → Lines → set Row/Column dividers to None |
| Clean background | Format → Dashboard → set shading to white or very light grey |
| Font consistency | Use same font (Tableau Book or Arial) across all sheets |
| No chart junk | Remove unnecessary borders, legends, axis labels where obvious |
| Add annotations | Worksheet → Annotate → Mark → explain the peak month |

---

## ❓ COMMON PROBLEMS & FIXES

| Problem | Fix |
|---------|-----|
| "Cannot find field" error | Make sure you selected the correct data source for that sheet |
| Numbers show as decimals | Right-click axis → Format → Number → 0 decimal places |
| Pie chart not showing | Click "Show Me" (top right) → select pie icon |
| Dashboard tiles overlapping | Click tile → drag the grey border to resize |
| Filter not working | Dashboard → Actions → check source and target sheets are correct |
| .twbx file too large | Exclude large CSVs — only `tableau_rfm_customers.csv` and `tableau_revenue_trends.csv` needed |

---

## 📞 CONTACT

Built by: **[Your Name]**  
Dataset: UCI Machine Learning Repository — Online Retail II  
Tools: Python 3.9, Tableau Desktop 2026.1
