# Power BI dashboard guide

Power BI report screenshots are in [screenshots/](screenshots/). Add the original `.pbix` file to this folder after fixing the What-if Analysis calculation and refreshing the report.

## Correct what-if measures

The following examples assume that the Power BI parameter measure [Return Reduction % Value] returns a fraction such as 0.20 for 20%. Substitute the actual parameter measure name from your PBIX.

```dax
Total Profit INR = SUM(textile_orders[Net_Profit])
Return Related Loss INR = SUM(textile_orders[Return_Related_Loss])

Potential Savings INR =
    [Return Related Loss INR] * [Return Reduction % Value]

Estimated Profit INR =
    [Total Profit INR] + [Potential Savings INR]

Potential Savings Lakh =
    DIVIDE([Potential Savings INR], 100000)

Estimated Profit Cr =
    DIVIDE([Estimated Profit INR], 10000000)

Current Profit Cr =
    DIVIDE([Total Profit INR], 10000000)

Profit Improvement % =
    DIVIDE([Potential Savings INR], [Total Profit INR])
```

If the parameter returns the whole number 20 rather than 0.20, divide it by 100 **once** inside the savings measure. Do not divide the fraction 0.20 by 100 again.

Format the last measure as Percentage with two decimal places. Format the crore/lakh measures as decimal values with the relevant unit in the card title (display units: None). Base all calculations on unrounded INR values, and use crore/lakh only as display conversions.

## Expected values at 20%

- Current profit: ₹3.51 Cr
- Potential savings: ₹16.30 Lakh
- Estimated profit: ₹3.68 Cr
- Profit improvement: 4.64%

Once fixed, optionally replace the original what-if screenshot with an updated screenshot, and update the matching caption in the main README to describe the corrected view. The attached business report preserves the original screenshot with the discrepancy identified on page 8.

## Before publishing

- Ensure all four report pages work with Ctrl + click navigation in Power BI Desktop.
- Clear slicer selections and confirm the unfiltered KPIs match the Python output.
- Confirm the 0%, 20% and 50% parameter settings give the validated estimates.
- Remove credentials, sensitive connection details and unrelated information from public source files.
- Cross-page slicer synchronization is not required by this package; test any synchronization you implement.
