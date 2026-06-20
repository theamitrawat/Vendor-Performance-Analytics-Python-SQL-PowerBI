import sqlite3
import pandas as pd
import logging
import os
from vendor_data_ingestion import ingest_db

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "inventory.db")
LOG_DIR = os.path.join(BASE_DIR, "logs")

os.makedirs(LOG_DIR, exist_ok=True)

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

if not logger.handlers:
    file_handler = logging.FileHandler(
        os.path.join(LOG_DIR, "get_vendor_summary.log"),
        mode="a",
    )
    file_handler.setFormatter(
        logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
    )
    logger.addHandler(file_handler)


def create_vendor_summary(conn):
    """
    Builds the vendor sales summary by joining purchases, purchase_prices,
    sales, and vendor_invoice tables.

    The query does three things:
    - FreightSummary: totals up freight cost per vendor from vendor_invoice
    - PurchaseSummary: aggregates purchase quantity and dollars per vendor/brand,
      joined with purchase_prices to get the actual selling price and volume
    - SalesSummary: totals up sales quantity, dollars, and excise tax per vendor/brand

    Then it joins all three together so each row is one vendor-brand combination
    with all the financial metrics in one place. Results are ordered by total
    purchase dollars descending so the biggest vendors show up first.

    Args:
        conn: sqlite3 database connection

    Returns:
        DataFrame with columns: VendorNumber, VendorName, Brand, Description,
        PurchasePrice, ActualPrice, Volume, TotalPurchaseQuantity,
        TotalPurchaseDollars, TotalSalesQuantity, TotalSalesDollars,
        TotalSalesPrice, TotalExciseTax, FreightCost
    """
    Vendor_Sales_Summary = pd.read_sql_query("""WITH 
    FreightSummary AS (
        SELECT
            VendorNumber,
            SUM(Freight) AS FreightCost
        FROM vendor_invoice
        GROUP BY VendorNumber
    ),
    PurchaseSummary AS (
        SELECT
            p.VendorNumber,
            p.VendorName,
            p.Brand,
            p.Description,
            p.PurchasePrice,
            pp.Price AS ActualPrice,
            pp.Volume,
            SUM(p.Quantity) AS TotalPurchaseQuantity,
            SUM(p.Dollars) AS TotalPurchaseDollars
        FROM purchases p
        JOIN purchase_prices pp
            ON p.VendorNumber = pp.VendorNumber
            AND p.Brand = pp.Brand
        WHERE p.PurchasePrice > 0
        GROUP BY 1, 2, 3, 4, 5, 6, 7
    ),
    SalesSummary AS (
        SELECT
            VendorNo,
            Brand,
            SUM(SalesDollars) AS TotalSalesDollars,
            SUM(SalesPrice) AS TotalSalesPrice,
            SUM(SalesQuantity) AS TotalSalesQuantity,
            SUM(ExciseTax) AS TotalExciseTax
        FROM sales
        GROUP BY VendorNo, Brand
    )
    SELECT
        ps.VendorNumber,
        ps.VendorName,
        ps.Brand,
        ps.Description,
        ps.PurchasePrice,
        ps.ActualPrice,
        ps.Volume,
        ps.TotalPurchaseQuantity,
        ps.TotalPurchaseDollars,
        ss.TotalSalesQuantity,
        ss.TotalSalesDollars,
        ss.TotalSalesPrice,
        ss.TotalExciseTax,
        fs.FreightCost
    FROM PurchaseSummary ps
    LEFT JOIN SalesSummary ss
        ON ps.VendorNumber = ss.VendorNo
        AND ps.Brand = ss.Brand
    LEFT JOIN FreightSummary fs
        ON ps.VendorNumber = fs.VendorNumber
    ORDER BY ps.TotalPurchaseDollars DESC
    """, conn)

    return Vendor_Sales_Summary

def clean_data(df):
    """
    Cleans the vendor summary DataFrame and adds derived KPI columns.

    Steps:
    - Converts Volume to float (comes in as object/string from SQLite)
    - Fills missing values with 0 — this assumes that if a vendor-brand combo
      has no sales record it means zero sales happened (not that data is missing).
      This is a simplification and may affect margin calculations for low-volume products.
    - Strips leading/trailing whitespace from VendorName and Description
    - Adds GrossProfit, ProfitMargin, StockTurnover, SalesToPurchaseRatio

    Args:
        df: raw DataFrame from create_vendor_summary()

    Returns:
        Cleaned DataFrame with 4 additional KPI columns
    """
    # changing datatype to float
    df['Volume'] = df['Volume'].astype('float')

    # filling missing value with 0
    # assumption: missing sales = no sales occurred for that vendor-brand combo
    df.fillna(0, inplace=True)

    # removing spaces from categorical columns
    df['VendorName'] = df['VendorName'].str.strip()
    df['Description'] = df['Description'].str.strip()

    # creating new columns for better analysis
    df['GrossProfit'] = df['TotalSalesDollars'] - df['TotalPurchaseDollars']
    df['ProfitMargin'] = 0
    df.loc[df['TotalSalesDollars'] != 0, 'ProfitMargin'] = (
        df['GrossProfit'] / df['TotalSalesDollars']
    ) * 100
    df['StockTurnover'] = (df['TotalSalesQuantity'] / df['TotalPurchaseQuantity'])
    df['SalesToPurchaseRatio'] = (df['TotalSalesDollars'] / df['TotalPurchaseDollars'])

    return df


if __name__ == '__main__':
    # creating database connection
    conn = sqlite3.connect(DB_PATH)

    logger.info('Creating Vendor Summary Table.....')
    summary_df = create_vendor_summary(conn)
    logger.info(summary_df.head())

    logger.info('Cleaning Data.....')
    clean_df = clean_data(summary_df)
    logger.info(clean_df.head())

    logger.info('Ingesting data.....')
    ingest_db(clean_df, 'vendor_sales_summary', conn)

    conn.close()
    logger.info('Completed')
    print('vendor_sales_summary table created successfully')
