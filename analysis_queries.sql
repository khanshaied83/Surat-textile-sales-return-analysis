-- MySQL 8+: run after data import. All money values are INR unless otherwise noted.
USE surat_textile_analysis;

-- 01. Row count and order uniqueness
SELECT COUNT(*) AS row_count, COUNT(DISTINCT Order_ID) AS unique_orders
FROM textile_orders;

-- 02. Executive KPIs (weighted rates, not average row-level percentages)
SELECT COUNT(DISTINCT Order_ID) AS total_orders,
       SUM(Quantity) AS ordered_units,
       SUM(Returned_Quantity) AS returned_units,
       SUM(Damaged_Quantity) AS damaged_units,
       ROUND(SUM(Total_Sales), 2) AS gross_sales_inr,
       ROUND(SUM(Net_Revenue), 2) AS net_revenue_inr,
       ROUND(SUM(Net_Profit), 2) AS net_profit_inr,
       ROUND(100.0 * SUM(Returned_Quantity) / NULLIF(SUM(Quantity), 0), 4) AS return_rate_pct,
       ROUND(100.0 * SUM(Net_Profit) / NULLIF(SUM(Net_Revenue), 0), 4) AS profit_margin_pct,
       ROUND(SUM(Return_Related_Loss), 2) AS return_related_loss_inr,
       SUM(CASE WHEN Net_Profit < 0 THEN 1 ELSE 0 END) AS loss_making_orders
FROM textile_orders;

-- 03. Market performance
SELECT Market,
       ROUND(SUM(Total_Sales) / 10000000, 2) AS sales_cr,
       ROUND(SUM(Net_Profit) / 100000, 2) AS profit_lakh,
       ROUND(100.0 * SUM(Returned_Quantity) / NULLIF(SUM(Quantity), 0), 2) AS return_rate_pct,
       ROUND(100.0 * SUM(Net_Profit) / NULLIF(SUM(Net_Revenue), 0), 2) AS profit_margin_pct
FROM textile_orders
GROUP BY Market ORDER BY SUM(Total_Sales) DESC;

-- 04. Monthly sales, profit and returns
SELECT Year, Month_Number, Month,
       ROUND(SUM(Total_Sales) / 10000000, 2) AS sales_cr,
       ROUND(SUM(Net_Profit) / 10000000, 2) AS profit_cr,
       ROUND(100.0 * SUM(Returned_Quantity) / NULLIF(SUM(Quantity), 0), 2) AS return_rate_pct
FROM textile_orders
GROUP BY Year, Month_Number, Month ORDER BY Year, Month_Number;

-- 05. Design-level performance
SELECT Saree_Design,
       SUM(Quantity) AS ordered_units,
       SUM(Returned_Quantity) AS returned_units,
       ROUND(100.0 * SUM(Returned_Quantity) / NULLIF(SUM(Quantity), 0), 2) AS return_rate_pct,
       ROUND(100.0 * SUM(Net_Profit) / NULLIF(SUM(Net_Revenue), 0), 2) AS profit_margin_pct,
       ROUND(SUM(Return_Related_Loss) / 100000, 2) AS loss_lakh
FROM textile_orders GROUP BY Saree_Design ORDER BY return_rate_pct DESC;

-- 06. Fabric-level performance
SELECT Fabric_Type,
       ROUND(SUM(Net_Profit) / 100000, 2) AS profit_lakh,
       ROUND(100.0 * SUM(Returned_Quantity) / NULLIF(SUM(Quantity), 0), 2) AS return_rate_pct
FROM textile_orders GROUP BY Fabric_Type ORDER BY SUM(Net_Profit) DESC;

-- 07. Return reasons (exclude non-returned orders)
SELECT Return_Reason, SUM(Returned_Quantity) AS returned_units,
       ROUND(SUM(Return_Related_Loss) / 100000, 2) AS loss_lakh
FROM textile_orders WHERE Returned_Quantity > 0
GROUP BY Return_Reason ORDER BY SUM(Return_Related_Loss) DESC;

-- 08. Loss-component reconciliation
SELECT ROUND(SUM(Lost_Gross_Profit), 2) AS lost_gross_profit_inr,
       ROUND(SUM(Damage_Loss), 2) AS damage_loss_inr,
       ROUND(SUM(Return_Handling_Cost), 2) AS handling_cost_inr,
       ROUND(SUM(Return_Related_Loss), 2) AS total_return_related_loss_inr
FROM textile_orders;

-- 09. Ten orders with the lowest net profit
SELECT Order_ID, Market, Fabric_Type, Saree_Design, Return_Reason, Net_Profit
FROM textile_orders WHERE Net_Profit < 0
ORDER BY Net_Profit ASC, Order_ID ASC LIMIT 10;

-- 10. What-if scenarios: proportional reduction of modeled loss.
WITH baseline AS (
    SELECT SUM(Net_Profit) AS profit, SUM(Return_Related_Loss) AS modeled_loss
    FROM textile_orders
), scenarios AS (
    SELECT 0.00 AS reduction UNION ALL SELECT 0.10 UNION ALL
    SELECT 0.20 UNION ALL SELECT 0.30 UNION ALL SELECT 0.50
)
SELECT ROUND(reduction * 100, 0) AS reduction_pct,
       ROUND(modeled_loss * reduction / 100000, 2) AS savings_lakh,
       ROUND((profit + modeled_loss * reduction) / 10000000, 2) AS estimated_profit_cr,
       ROUND(100 * modeled_loss * reduction / NULLIF(profit, 0), 2) AS profit_uplift_pct
FROM scenarios CROSS JOIN baseline ORDER BY reduction;

-- 11. Null margin is expected for zero net revenue; no rows should be returned.
SELECT Order_ID, Net_Revenue, Profit_Margin
FROM textile_orders WHERE Profit_Margin IS NULL AND Net_Revenue <> 0;
