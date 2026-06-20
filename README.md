# Vendor Performance Analytics

A data analytics project that analyzes vendor and product performance for a retail liquor distribution business. Built using Python, SQL (SQLite), and Power BI.

---

## What this project does

The goal was to answer a few business questions:

- Which vendors and brands are the most profitable?
- Are there products with high margins but low sales that could benefit from better promotion?
- Does buying in bulk actually reduce unit cost?
- Which vendors have slow-moving stock (low inventory turnover)?
- How much capital is locked in unsold inventory?
- Is there a statistically significant difference in profit margins between high-revenue and low-revenue vendors?

---

## Data

The raw data lives in the `Data/` folder as CSV files:

| File | Description | Rows |
|---|---|---|
| `begin_inventory.csv` | Opening stock at start of period | ~206K |
| `end_inventory.csv` | Closing stock at end of period | ~224K |
| `purchase_prices.csv` | Product catalog with pricing | ~12K |
| `vendor_invoice.csv` | Freight/shipping invoices per vendor | ~5.5K |

Two additional large files (`purchases` and `sales`) are also loaded — these contain ~2.4M and ~12.8M rows respectively and are the main transaction tables.

---

## Project Structure

```
├── Data/                          # Raw CSV files
├── notebook/
│   ├── vendor_data_ingestion.ipynb    # Step 1: Load CSVs into SQLite
│   ├── EDA.ipynb                      # Step 2: Explore the raw tables
│   └── vendor_performance_analysis.ipynb  # Step 3: Main analysis
├── vendor_data_ingestion.py       # Script version of the ingestion step
├── get_vendor_summary.py          # Builds the aggregated summary table
├── inventory.db                   # SQLite database (generated)
├── logs/                          # Log files from ingestion and summary steps
└── requirements.txt
```

---

## How to run it

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Load the data into SQLite

```bash
python vendor_data_ingestion.py
```

This reads all CSV files from the `Data/` folder and loads them into `inventory.db`. Takes around 5-6 minutes because of the large sales table.

### 3. Build the vendor summary table

```bash
python get_vendor_summary.py
```

This runs a multi-table SQL query to join purchases, sales, and invoice data, then writes the result as `vendor_sales_summary` in the database.

### 4. Run the analysis

Open `notebook/vendor_performance_analysis.ipynb` in Jupyter and run all cells.

---

## Key metrics computed

| Metric | Formula |
|---|---|
| GrossProfit | TotalSalesDollars - TotalPurchaseDollars |
| ProfitMargin | (GrossProfit / TotalSalesDollars) × 100 |
| StockTurnover | TotalSalesQuantity / TotalPurchaseQuantity |
| SalesToPurchaseRatio | TotalSalesDollars / TotalPurchaseDollars |

---

## Tech stack

- **Python** — pandas, SQLAlchemy, matplotlib, seaborn, scipy
- **SQL** — SQLite with CTEs for the aggregation logic
- **Power BI** — dashboard connecting to the SQLite database
- **Jupyter Notebooks** — for interactive EDA and analysis

---

## A few notes / known limitations

- Missing sales values are filled with 0, which assumes no sales = zero revenue. This can distort margin calculations for products that genuinely have missing data.
- FreightCost is assigned at the vendor level (same value for all products of a vendor), so it doesn't reflect actual per-product shipping cost.
- The dataset covers a single year (2024).
