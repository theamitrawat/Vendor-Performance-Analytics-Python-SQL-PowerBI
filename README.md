# Vendor Performance Analytics

This project analyzes vendor, brand, purchasing, sales, freight, and inventory data for a retail liquor distribution business. It uses Python and SQLite for the data pipeline and analysis, with a Power BI dashboard for reporting.

## Dashboard Preview

<img width="1429" height="804" alt="image" src="https://github.com/user-attachments/assets/998fc78e-f71a-4de8-8798-aa953a671d80" />


## Business Questions

The analysis is focused on answering:

- Which vendors and brands generate the most sales and profit?
- Which products have high margins but low sales volume?
- Does buying in bulk reduce unit purchase cost?
- Which vendors have slow-moving stock or weak inventory turnover?
- How much capital is tied up in unsold inventory?
- Is there a statistically significant difference in profit margins between high-revenue and low-revenue vendors?

## Project Structure

```text
.
|-- Data/
|   |-- begin_inventory.csv
|   |-- end_inventory.csv
|   |-- purchase_prices.csv
|   `-- vendor_invoice.csv
|-- notebook/
|   |-- vendor_data_ingestion.ipynb
|   |-- EDA.ipynb
|   `-- vendor_performance_analysis.ipynb
|-- vendor_data_ingestion.py
|-- get_vendor_summary.py
|-- requirements.txt
|-- assets/
|   `-- vendor-performance-dashboard.png
|-- Vendor Performance Dashboard.pbix
|-- Vendor_Performance_Analysis_Business_Problem.pdf
`-- README.md
```

Generated files such as `inventory.db`, `logs/`, and `__pycache__/` are ignored by git.

## Data

The tracked CSV files in `Data/` are:

| File | Description | Rows |
| --- | --- | ---: |
| `begin_inventory.csv` | Opening inventory snapshot | 206,529 |
| `end_inventory.csv` | Closing inventory snapshot | 224,489 |
| `purchase_prices.csv` | Product, vendor, purchase price, and retail price details | 12,261 |
| `vendor_invoice.csv` | Vendor-level freight invoice data | 5,543 |

The local SQLite database used for the full analysis also contains two large transaction tables:

| Table | Description | Rows |
| --- | --- | ---: |
| `purchases` | Purchase transactions | 2,372,474 |
| `sales` | Sales transactions | 12,825,363 |

These large transaction files are required to rebuild the full `vendor_sales_summary` table from scratch. If you clone or share this repository without `inventory.db`, add the missing `purchases.csv` and `sales.csv` files to `Data/` before running the ingestion step.

## Workflow

1. `vendor_data_ingestion.py` reads every CSV in `Data/` and writes each file to a same-named table in `inventory.db`.
2. `get_vendor_summary.py` joins purchases, sales, purchase prices, and vendor invoice data.
3. The script cleans the joined data and creates the `vendor_sales_summary` table.
4. The analysis notebook uses the summary table for EDA, KPI calculations, statistical testing, and visualization.
5. `Vendor Performance Dashboard.pbix` presents the final vendor performance dashboard in Power BI.

## Setup

Create and activate a virtual environment, then install dependencies:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## How to Run

Load the CSV files into SQLite:

```bash
python vendor_data_ingestion.py
```

Build the cleaned vendor summary table:

```bash
python get_vendor_summary.py
```

Run the notebook analysis by opening `notebook/vendor_performance_analysis.ipynb` in Jupyter, VS Code, or another notebook environment.

Open the Power BI dashboard:

```text
Vendor Performance Dashboard.pbix
```

## Key Metrics

| Metric | Formula |
| --- | --- |
| `GrossProfit` | `TotalSalesDollars - TotalPurchaseDollars` |
| `ProfitMargin` | `(GrossProfit / TotalSalesDollars) * 100` |
| `StockTurnover` | `TotalSalesQuantity / TotalPurchaseQuantity` |
| `SalesToPurchaseRatio` | `TotalSalesDollars / TotalPurchaseDollars` |

## Tech Stack

- Python: pandas, numpy, SQLAlchemy
- SQL: SQLite
- Visualization: matplotlib, seaborn, Power BI
- Statistics: scipy
- Notebook environment: Jupyter / ipykernel

## Notes and Limitations

- Missing values are filled with `0` in the summary table. For sales columns, this assumes that missing sales records mean no sales occurred.
- Freight cost is aggregated at the vendor level, so it is not a precise per-product shipping cost.
- `purchases` and `sales` are very large compared with the tracked CSV files. Keep them out of git unless you use a large-file storage strategy.
- The Power BI file expects the local data model or database connection to be available on the machine where it is opened.
