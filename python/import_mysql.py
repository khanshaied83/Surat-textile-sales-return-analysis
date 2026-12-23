"""Optional fresh-database import; preserves Excel's blank margins as SQL NULL.
Existing rows are never overwritten or deleted.
"""
import getpass
from pathlib import Path

import mysql.connector
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATABASE = "surat_textile_analysis"
TABLE = "textile_orders"

SCHEMA = {
    "Order_ID": "VARCHAR(20) NOT NULL PRIMARY KEY",
    "Order_Date": "DATE NOT NULL",
    "Customer_ID": "VARCHAR(20) NOT NULL",
    "Market": "VARCHAR(50) NOT NULL",
    "Fabric_Type": "VARCHAR(50) NOT NULL",
    "Saree_Design": "VARCHAR(50) NOT NULL",
    "Quantity": "INT NOT NULL",
    "Cost_Price": "DECIMAL(18,2) NOT NULL",
    "Selling_Price": "DECIMAL(18,2) NOT NULL",
    "Returned_Quantity": "INT NOT NULL",
    "Return_Reason": "VARCHAR(50) NOT NULL",
    "Return_Status": "VARCHAR(50) NOT NULL",
    "Damaged_Quantity": "INT NOT NULL",
    "Transport_Cost": "DECIMAL(18,2) NOT NULL",
    "Return_Handling_Cost": "DECIMAL(18,2) NOT NULL",
    "Total_Sales": "DECIMAL(18,2) NOT NULL",
    "Return_Amount": "DECIMAL(18,2) NOT NULL",
    "Net_Revenue": "DECIMAL(18,2) NOT NULL",
    "Net_Quantity": "INT NOT NULL",
    "Product_Cost": "DECIMAL(18,2) NOT NULL",
    "Damage_Loss": "DECIMAL(18,2) NOT NULL",
    "Net_Profit": "DECIMAL(18,2) NOT NULL",
    "Return_Rate": "DECIMAL(10,2) NOT NULL",
    "Profit_Margin": "DECIMAL(10,2) NULL",
    "Year": "INT NOT NULL",
    "Month": "VARCHAR(15) NOT NULL",
    "Month_Number": "INT NOT NULL",
    "Quarter": "INT NOT NULL",
    "Profit_Status": "VARCHAR(20) NOT NULL",
    "Lost_Gross_Profit": "DECIMAL(18,2) NOT NULL",
    "Return_Related_Loss": "DECIMAL(18,2) NOT NULL",
}


def main():
    df = pd.read_excel(ROOT / "data" / "final_textile_orders.xlsx")
    if set(df.columns) != set(SCHEMA):
        raise ValueError("Workbook columns do not match the expected schema.")
    df = df[list(SCHEMA)].copy()
    df["Order_Date"] = df["Order_Date"].dt.date
    records = [
        tuple(None if pd.isna(value) else value for value in row)
        for row in df.itertuples(index=False, name=None)
    ]
    connection = mysql.connector.connect(
        host=input("MySQL host [localhost]: ").strip() or "localhost",
        port=int(input("MySQL port [3306]: ").strip() or "3306"),
        user=input("MySQL username [root]: ").strip() or "root",
        password=getpass.getpass("MySQL password: "),
    )
    cursor = connection.cursor()
    try:
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{DATABASE}`")
        cursor.execute(f"USE `{DATABASE}`")
        fields = ", ".join(f"`{name}` {dtype}" for name, dtype in SCHEMA.items())
        cursor.execute(f"CREATE TABLE IF NOT EXISTS `{TABLE}` ({fields}) ENGINE=InnoDB")
        cursor.execute(f"SELECT COUNT(*) FROM `{TABLE}`")
        if cursor.fetchone()[0]:
            print("Table already contains rows. Nothing was changed. Use your existing data.")
            return
        columns = ", ".join(f"`{name}`" for name in SCHEMA)
        placeholders = ", ".join(["%s"] * len(SCHEMA))
        statement = f"INSERT INTO `{TABLE}` ({columns}) VALUES ({placeholders})"
        cursor.executemany(statement, records)
        cursor.execute(f"SELECT COUNT(*) FROM `{TABLE}`")
        count = cursor.fetchone()[0]
        if count != len(records):
            raise RuntimeError(f"Expected {len(records)} rows; found {count}.")
        connection.commit()
        print(f"Imported {count} orders successfully.")
    except Exception:
        connection.rollback()
        raise
    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":
    main()
