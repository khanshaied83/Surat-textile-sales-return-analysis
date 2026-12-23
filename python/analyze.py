"""Reproduce the headline KPIs, validation checks and business breakdowns.

The final workbook contains synthetic transactions and modeled cost fields.
Run from the repository root: python python/analyze.py
"""
from pathlib import Path
import json

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "final_textile_orders.xlsx"
RESULTS = ROOT / "results"


def metrics(df):
    quantity = int(df["Quantity"].sum())
    returned = int(df["Returned_Quantity"].sum())
    sales = float(df["Total_Sales"].sum())
    revenue = float(df["Net_Revenue"].sum())
    profit = float(df["Net_Profit"].sum())
    return {
        "orders": int(df["Order_ID"].nunique()),
        "ordered_units": quantity,
        "returned_units": returned,
        "damaged_units": int(df["Damaged_Quantity"].sum()),
        "gross_sales_inr": round(sales, 2),
        "returned_sales_inr": round(float(df["Return_Amount"].sum()), 2),
        "net_revenue_inr": round(revenue, 2),
        "net_profit_inr": round(profit, 2),
        "return_rate_pct": round(100 * returned / quantity, 4) if quantity else None,
        "profit_margin_pct": round(100 * profit / revenue, 4) if revenue else None,
        "return_related_loss_inr": round(float(df["Return_Related_Loss"].sum()), 2),
        "damage_loss_inr": round(float(df["Damage_Loss"].sum()), 2),
        "return_handling_cost_inr": round(float(df["Return_Handling_Cost"].sum()), 2),
        "loss_making_orders": int((df["Net_Profit"] < 0).sum()),
    }


def validate(df):
    expected = {
        "Total_Sales": df.Quantity * df.Selling_Price,
        "Return_Amount": df.Returned_Quantity * df.Selling_Price,
        "Net_Revenue": df.Total_Sales - df.Return_Amount,
        "Net_Quantity": df.Quantity - df.Returned_Quantity,
        "Product_Cost": df.Net_Quantity * df.Cost_Price,
        "Damage_Loss": df.Damaged_Quantity * df.Cost_Price,
        "Net_Profit": (
            df.Net_Revenue - df.Product_Cost - df.Damage_Loss
            - df.Transport_Cost - df.Return_Handling_Cost
        ),
        "Lost_Gross_Profit": df.Returned_Quantity * (df.Selling_Price - df.Cost_Price),
        "Return_Related_Loss": (
            df.Lost_Gross_Profit + df.Damage_Loss + df.Return_Handling_Cost
        ),
    }
    checks = {
        "rows": int(len(df)),
        "columns": int(len(df.columns)),
        "unique_orders": int(df.Order_ID.nunique()),
        "duplicate_rows": int(df.duplicated().sum()),
        "duplicate_order_ids": int(df.Order_ID.duplicated().sum()),
        "quantity_violations": int(
            (
                (df.Quantity <= 0) | (df.Returned_Quantity < 0)
                | (df.Returned_Quantity > df.Quantity)
                | (df.Damaged_Quantity < 0)
                | (df.Damaged_Quantity > df.Returned_Quantity)
            ).sum()
        ),
        "null_profit_margin_rows": int(df.Profit_Margin.isna().sum()),
        "null_margin_with_nonzero_revenue": int(
            (df.Profit_Margin.isna() & (df.Net_Revenue != 0)).sum()
        ),
        "formula_mismatches_over_one_paisa": {
            column: int(((df[column] - value).abs() > 0.01 + 1e-9).sum())
            for column, value in expected.items()
        },
    }
    return checks


def breakdown(df, column, filename, sort_by=None):
    records = [{"category": str(name), **metrics(group)}
               for name, group in df.groupby(column, sort=True)]
    result = pd.DataFrame(records)
    if sort_by is not None:
        result = result.sort_values(sort_by, ascending=False)
    result.to_csv(RESULTS / filename, index=False)


def main():
    df = pd.read_excel(SOURCE)
    RESULTS.mkdir(exist_ok=True)
    kpis = metrics(df)
    checks = validate(df)
    assert checks["duplicate_order_ids"] == 0, "Duplicate orders found"
    assert checks["quantity_violations"] == 0, "Quantity consistency failed"
    assert checks["null_margin_with_nonzero_revenue"] == 0
    assert not any(checks["formula_mismatches_over_one_paisa"].values())

    kpis.update({
        "customers": int(df.Customer_ID.nunique()),
        "date_from": str(df.Order_Date.min().date()),
        "date_to": str(df.Order_Date.max().date()),
    })
    for name, content in (("kpis", kpis), ("validation", checks)):
        (RESULTS / f"{name}.json").write_text(
            json.dumps(content, indent=2) + "\n", encoding="utf-8"
        )
    breakdown(df, "Market", "market_analysis.csv", "gross_sales_inr")
    breakdown(df, "Fabric_Type", "fabric_analysis.csv", "net_profit_inr")
    breakdown(df, "Saree_Design", "design_analysis.csv", "return_rate_pct")
    breakdown(df, "Return_Reason", "return_reason_analysis.csv", "return_related_loss_inr")
    df["Year_Month"] = df["Order_Date"].dt.strftime("%Y-%m")
    breakdown(df, "Year_Month", "monthly_analysis.csv")

    profit = float(df.Net_Profit.sum())
    loss = float(df.Return_Related_Loss.sum())
    scenarios = []
    for reduction in [0, 0.1, 0.2, 0.3, 0.5]:
        savings = loss * reduction
        scenarios.append({
            "reduction_pct": int(reduction * 100),
            "savings_inr": round(savings, 2),
            "estimated_profit_inr": round(profit + savings, 2),
            "profit_uplift_pct": round(savings / profit * 100, 4) if profit else None,
        })
    pd.DataFrame(scenarios).to_csv(RESULTS / "what_if_scenarios.csv", index=False)
    df.nsmallest(10, "Net_Profit")[
        ["Order_ID", "Market", "Fabric_Type", "Saree_Design", "Return_Reason", "Net_Profit"]
    ].to_csv(RESULTS / "top_10_loss_orders.csv", index=False)
    print(json.dumps(kpis, indent=2))
    print("Validation passed. Results saved to results/.")


if __name__ == "__main__":
    main()
