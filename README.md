# Surat Textile & Saree Wholesale Analysis

An end-to-end data analytics portfolio project examining wholesale sales, product returns, profitability and opportunities to reduce modeled return-related losses in Surat's textile business.

**Project author:** Shaied Khan  
**Period:** January–December 2025 | **Dataset:** 5,000 synthetic orders, 31 columns | **Tools:** Python, Excel, MySQL, Power BI

> This is a simulated business case study, not an analysis of actual Surat textile business transactions. All insights and scenarios apply to the supplied synthetic dataset.

## Business questions

- Which markets, fabrics and saree designs generate the most sales and profit?
- Which products experience the highest return rates?
- What reasons contribute the largest financial losses?
- How much could modeled profit improve if return-related losses were reduced?

## Executive summary

| KPI | Result |
| --- | ---: |
| Total orders | 5,000 |
| Unique customers | 500 |
| Gross sales | ₹18.27 Cr |
| Net revenue | ₹16.42 Cr |
| Net profit | ₹3.51 Cr |
| Ordered units | 276,748 |
| Returned units | 28,024 |
| Return rate | 10.13% |
| Profit margin | 21.40% |
| Return-related loss | ₹81.48 Lakh |
| Loss-making orders | 365 (7.30%) |

Return rate is total returned quantity divided by total ordered quantity. Profit margin is total net profit divided by total net revenue. Both are weighted aggregate measures, not averages of row-level percentages.

## Dashboard previews

### 1. Executive overview

![Executive overview dashboard](dashboard/screenshots/executive-overview.webp)

### 2. Return analysis

![Return analysis dashboard](dashboard/screenshots/return-analysis.webp)

### 3. Profit & loss analysis

![Profit and loss dashboard](dashboard/screenshots/profit-loss-analysis.webp)

### 4. Profit improvement simulator

![Original what-if dashboard screenshot](dashboard/screenshots/what-if-analysis-original.webp)

**Known issue:** The original what-if screenshot displays ₹0.16 Lakh savings when a 20% reduction is selected. The validated result is ₹16.30 Lakh; see the [scenario table](#what-if-analysis) and [DAX correction guide](dashboard/README.md). The screenshot is retained as documentation of the original dashboard, not as the validated result.

## Key business insights

| Finding | Business implication |
| --- | --- |
| Bombay Market generated the highest sales (₹4.67 Cr); Salabatpura generated the highest net profit (₹89.47 Lakh). | Assess return and cost performance along with sales volume. |
| September recorded the highest monthly sales; May the highest monthly profit. | Review demand and return patterns before choosing stock levels. |
| Floral Print had an 18.16% return rate; Digital Print had 14.68%. | Prioritize inspection of high-return designs. |
| Polyester generated the highest fabric-level net profit (₹62.62 Lakh). | Protect profitable product mix while monitoring demand. |
| Plain designs achieved the highest profit margin (22.83%). | Assess opportunities to increase their share without sacrificing demand. |
| Poor Quality, Damaged Product and Fabric Defect generated the three largest return-related financial losses. | Target quality checks, packaging and handling. |

The model identifies ₹81.48 Lakh in return-related loss: ₹46.16 Lakh lost gross profit, ₹31.12 Lakh damage loss and ₹4.20 Lakh return handling cost. Returned sales value (₹1.85 Cr) is a separate measure and must not be added to modeled profit loss.

## What-if analysis

Assuming other modeled conditions remain unchanged:

| Reduction in return-related loss | Potential savings | Estimated net profit | Profit uplift |
| ---: | ---: | ---: | ---: |
| 0% | ₹0.00 Lakh | ₹3.51 Cr | 0.00% |
| 10% | ₹8.15 Lakh | ₹3.59 Cr | 2.32% |
| 20% | ₹16.30 Lakh | ₹3.68 Cr | 4.64% |
| 30% | ₹24.44 Lakh | ₹3.76 Cr | 6.96% |
| 50% | ₹40.74 Lakh | ₹3.92 Cr | 11.60% |

Scenarios use full-precision figures before display rounding. They are sensitivity estimates before intervention costs, not forecasts or guaranteed savings.

## Workflow

1. Prepare and clean the synthetic order dataset; retain null profit margins for zero net revenue.
2. Explore market, product, monthly, return and profitability trends with Python.
3. Perform aggregation and cross-checks using MySQL.
4. Present KPI cards, charts, slicers and what-if analysis in four Power BI report pages.
5. Translate the findings into business recommendations and document limitations.

## Repository contents

| Folder / file | Purpose |
| --- | --- |
| [data/](data/) | Final Excel dataset |
| [python/](python/) | Reproducible analysis and optional MySQL importer |
| [sql/](sql/) | SQL KPI and business analysis queries |
| [results/](results/) | Validated KPI, quality checks and analysis tables |
| [dashboard/](dashboard/) | Power BI screenshots and DAX correction notes |
| [reports/](reports/) | Professional business analysis report in PDF and Word |
| [requirements.txt](requirements.txt) | Python dependencies |

The Python and SQL scripts packaged here are independently prepared reproducibility scripts for the final dataset. They are not copies of the project's original source scripts. The original Power BI .pbix and data-generation/EDA files are not included in this package; add them if available.

## Reproduce the analysis

### Python

From the repository root in the VS Code terminal:

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe python/analyze.py
```

On macOS/Linux, use `.venv/bin/python` in place of `.venv\Scripts\python.exe`.

The script reads the workbook, verifies order uniqueness, quantity consistency and financial formulas, and writes CSV/JSON results into `results/`. For example, see [KPI results](results/kpis.json) and [scenario results](results/what_if_scenarios.csv).

### MySQL

If the database already contains all 5,000 orders, skip the optional import and run [analysis_queries.sql](sql/analysis_queries.sql) in MySQL Workbench. For a fresh local database:

```powershell
.venv\Scripts\python.exe python/import_mysql.py
```

The optional importer prompts for connection details and will not overwrite a populated table. It creates `surat_textile_analysis.textile_orders` and preserves missing profit margins as SQL NULL. It requires a running MySQL server and an account with the necessary permissions. Then open the SQL query file in MySQL Workbench and execute it. Compare the result with the Python KPI output.

### Power BI

Open the original project PBIX if available, reconnect to the local MySQL data source or workbook, and refresh. See the [dashboard guide](dashboard/README.md) for the correct what-if measures. The interactive PBIX was not available for packaging or testing.

## Recommendations

- Introduce pre-dispatch inspection for Floral Print and Digital Print.
- Strengthen quality checks and supplier/lot-level defect monitoring.
- Improve protective packaging to reduce damage.
- Verify design, color and quantity at dispatch.
- Monitor monthly and market-level return rates.
- Pilot interventions, measure their cost, and compare actual changes against a consistent baseline.

## Reports

- [Business Analysis Report — PDF](reports/Business_Analysis_Report.pdf)
- [Business Analysis Report — Word](reports/Business_Analysis_Report.docx)

The report contains detailed analysis, financial reconciliation, all dashboard previews, scenario validation, prioritized recommendations and limitations.

## Limitations

The synthetic dataset represents simplified business conditions. Actual market performance, overheads, taxes, supplier performance and intervention costs are not measured. The what-if model assumes proportional loss reduction and unchanged other modeled conditions. The dashboard previews are static; the original PBIX is required for interaction testing.

## Author

**Shaied Khan** · B.Tech Computer Science & Engineering  
Data Analytics Portfolio Project
