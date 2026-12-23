# E-Commerce Sales and Customer Behaviour Analysis — Final Report

## Executive summary

This report analyzes the **full attached Online Retail II workbook**, all sheets and all rows. The source has 1,067,371 transaction lines across 2 workbook tabs. After removing 34,335 exact duplicate transaction rows, the cleaned dataset contains 1,033,036 rows. Gross positive-sales revenue for completed invoices is **£20,476,260.45** across **40,077** distinct invoices and **11,205,148** units. The largest gross positive-sales market is **United Kingdom** (£17,410,196.12); the highest-revenue product is **Manual**; and peak monthly sales occurred in **November 2011** (£1,503,866.78).

> **Metric definition:** “Gross positive-sales revenue” sums `Quantity × UnitPrice` only for non-cancelled lines with positive quantity and positive unit price. Returns and cancellation invoices are retained and reported separately, rather than silently netted into gross sales. Amounts are in pounds sterling (GBP/£), as specified by UCI.

## Dataset source and business context

The dataset is the UCI Machine Learning Repository's [Online Retail II dataset](https://archive.ics.uci.edu/dataset/502/online+retail+ii), donated by Daqing Chen on 20 September 2019 and licensed **CC BY 4.0**. UCI describes it as transactions from a UK-registered, non-store online retailer that mainly sold unique all-occasion giftware; many customers were wholesalers. The coverage is 1 December 2009 through 9 December 2011. The data contain 1,067,371 rows and eight transaction attributes. This context matters because wholesale orders can create very large quantities and invoice values, while cancellations, returns and missing customer IDs materially affect interpretation.

| Field | Meaning | Role / treatment |
|---|---|---|
| `InvoiceNo` | Transaction/invoice number; a leading `C` marks a cancellation | Identifier; preserved as text |
| `StockCode` | Product/item code | Identifier; preserved as text |
| `Description` | Product description | Text, whitespace-normalized; missing descriptions retained |
| `Quantity` | Units on the invoice line | Numeric; negative quantities can denote returns |
| `InvoiceDate` | Timestamp when the transaction was generated | Converted to datetime |
| `UnitPrice` | Unit price in GBP | Numeric; zero/negative values flagged and retained |
| `CustomerID` | Customer number | Nullable identifier; missing values retained |
| `Country` | Customer's country of residence | Category/text; whitespace-normalized |

## Data quality and preprocessing

- The raw workbook is retained in `data/raw/online_retail_II.xlsx`; the input is never overwritten.
- Exact duplicate transaction rows were removed once; no random row sampling was used.
- Invoice and stock identifiers remain strings; `InvoiceDate` is parsed as datetime; quantity and price are numeric; customer IDs are nullable integers.
- Text whitespace is normalized. Missing customer IDs remain missing because these sales can still be analyzed at product/country level; the customer-spend ranking excludes unknown IDs only for customer-specific aggregation.
- Zero quantity, zero/negative price, unparseable dates, missing descriptions, cancellations and returns are identified/flagged. No negative quantity or cancellation row is deleted.
- Potential positive-sales outliers are flagged using Tukey's 1.5×IQR rule on positive-sale quantity, unit price, and line revenue. **84,954** positive-sales line revenues exceed the IQR upper fence of £38.06; these remain in the dataset because they may be legitimate wholesale orders.
- 235,151 rows have missing `CustomerID` (**22.76%** of cleaned rows).

See `reports/data_quality_summary.json` and `outputs/reports/quality_and_kpi_summary.json` for complete counts and bounds.

## Sales performance

- Gross positive-sales revenue: **£20,476,260.45**.
- Positive-sales invoices: **40,077**; positive transaction lines: **1,007,913**; units sold: **11,205,148**.
- Mean positive-sales line revenue: **£20.32**; mean invoice total: **£510.92**; mean unit price: **£4.07**.
- **3,393** negative-quantity non-cancellation lines are potential returns/adjustments; all 3,393 are recorded with zero or missing price, so a monetary return value cannot be estimated from this dataset. Net sales after returns are therefore not calculated.
- Cancellations: **8,292** invoices (19,104 lines) marked by a leading `C`; negative cancellation line value totals **£1,462,424.18** in absolute terms. This is reported separately from returns and gross sales to avoid mixing transaction states.
- Highest-sales month: **November 2011**; strongest weekday by gross revenue: **Thursday**.

## Product analysis

Products below are ranked on completed positive-sales lines. Contribution is the product's share of gross positive-sales revenue.

### Top 10 by revenue

| StockCode | Description | Revenue (£) | Units | Revenue share (%) |
| --- | --- | --- | --- | --- |
| M | Manual | 339,241.29 | 9634 | 1.66 |
| 22423 | REGENCY CAKESTAND 3 TIER | 330,590.32 | 26478 | 1.61 |
| DOT | DOTCOM POSTAGE | 309,854.11 | 1415 | 1.51 |
| 85123A | WHITE HANGING HEART T-LIGHT HOLDER | 261,168.73 | 94719 | 1.28 |
| 85099B | JUMBO BAG RED WHITE SPOTTY | 182,680.98 | 97176 | 0.89 |
| 23843 | PAPER CRAFT , LITTLE BIRDIE | 168,469.60 | 80995 | 0.82 |
| 47566 | PARTY BUNTING | 148,318.28 | 28200 | 0.72 |
| 84879 | ASSORTED COLOUR BIRD ORNAMENT | 129,324.49 | 80082 | 0.63 |
| POST | POSTAGE | 125,682.42 | 5363 | 0.61 |
| 22086 | PAPER CHAIN KIT 50'S CHRISTMAS | 117,760.29 | 35084 | 0.58 |

### Top 10 by quantity

| StockCode | Description | Units | Revenue (£) |
| --- | --- | --- | --- |
| 84077 | WORLD WAR 2 GLIDERS ASSTD DESIGNS | 106139 | 24,445.61 |
| 85099B | JUMBO BAG RED WHITE SPOTTY | 97176 | 182,680.98 |
| 21212 | PACK OF 72 RETRO SPOT CAKE CASES | 94884 | 51,825.15 |
| 85123A | WHITE HANGING HEART T-LIGHT HOLDER | 94719 | 261,168.73 |
| 22197 | POPCORN HOLDER , SMALL | 88499 | 79,520.20 |
| 23843 | PAPER CRAFT , LITTLE BIRDIE | 80995 | 168,469.60 |
| 84879 | ASSORTED COLOUR BIRD ORNAMENT | 80082 | 129,324.49 |
| 23166 | MEDIUM CERAMIC TOP STORAGE JAR | 78033 | 81,700.92 |
| 17003 | BROCADE RING PURSE | 70369 | 14,766.42 |
| 21977 | PACK OF 60 PINK PAISLEY CAKE CASES | 56061 | 28,081.73 |

### Lowest positive-revenue products

| StockCode | Description | Revenue (£) | Units |
| --- | --- | --- | --- |
| PADS | PADS TO MATCH ALL CUSHIONS | 0.02 | 17 |
| 84205C | HAPPY BIRTHDAY GINGER CAT CARD | 0.38 | 2 |
| 35930 | PINK HEART CHRISTMAS DECORATION | 0.38 | 1 |
| 20721 | OWLS CHARLOTTE BAG | 0.85 | 1 |
| TEST002 | This is a test product. | 1.00 | 1 |
| 35950 | FOLKART HEART CHRISTMAS DECORATIONS | 1.25 | 1 |
| 84845A | HOLLYHOCK SQUARE HANDY TIN | 1.25 | 1 |
| 35976B | WHITE SCANDINAVIAN HEART CHRISTMAS | 1.25 | 1 |
| 35980B | RED TOP SCANDINAVIAN HEART | 1.52 | 4 |
| 21585 | SWALLOW SMALL TUBE MATCHES | 1.65 | 1 |

## Customer behaviour

Among positive-sales records with a known customer ID, there are **5,878** identified customers. **4,255** have more than one distinct positive-sales invoice (**72.39%**). Mean total spend per identified customer is **£2,955.90**; median is **£867.74**. The highest-spending identified customer is **18102** (£580,987.04 across 145 invoices). Missing IDs limit the completeness of individual-level repeat-purchase analysis.

| CustomerID | Spend (£) | Invoices | Units | Country |
| --- | --- | --- | --- | --- |
| 18102 | 580,987.04 | 145 | 181645 | United Kingdom |
| 14646 | 528,602.52 | 151 | 367193 | Netherlands |
| 14156 | 313,437.62 | 156 | 164325 | EIRE |
| 14911 | 291,420.81 | 398 | 147972 | EIRE |
| 17450 | 244,784.25 | 51 | 83914 | United Kingdom |
| 13694 | 195,640.69 | 143 | 188201 | United Kingdom |
| 17511 | 172,132.87 | 60 | 117174 | United Kingdom |
| 16446 | 168,472.50 | 2 | 80997 | United Kingdom |
| 16684 | 147,142.77 | 55 | 104810 | United Kingdom |
| 12415 | 144,458.37 | 28 | 91447 | Australia |

## Geographic performance

| Country | Revenue (£) | Invoices | Units | Known customers | SalesLines |
| --- | --- | --- | --- | --- | --- |
| United Kingdom | 17,410,196.12 | 36,535 | 9187753 | 5,350 | 926,038 |
| EIRE | 658,767.31 | 626 | 336329 | 5 | 17,154 |
| Netherlands | 554,038.09 | 228 | 383879 | 22 | 5,085 |
| Germany | 425,019.71 | 789 | 225154 | 107 | 16,432 |
| France | 350,456.09 | 622 | 271901 | 95 | 13,639 |
| Australia | 169,283.46 | 95 | 103759 | 15 | 1,789 |
| Spain | 108,332.49 | 154 | 50307 | 41 | 3,662 |
| Switzerland | 100,685.59 | 93 | 52762 | 22 | 3,122 |
| Sweden | 91,869.82 | 105 | 88633 | 19 | 1,336 |
| Denmark | 68,580.69 | 43 | 237471 | 12 | 778 |

Country revenue and customer rankings are descriptive of this historical dataset; they are not adjusted for customer mix, fulfillment costs, taxes or exchange-rate changes.

## Statistical analysis

The following summaries are computed over **positive completed sales lines**, except the explicitly labeled invoice-level revenue row. Sample variance and standard deviation use `ddof=1`; quartiles are empirical 25th/50th/75th percentiles.

| Measure | count | Mean | Median | Mode (up to 3) | Minimum | Maximum | Range | Sample variance | Sample std. dev. | Q1 | Q2 | Q3 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Quantity_per_line | 1,007,913 | 11.12 | 4.00 | 1 | 1.00 | 80,995.00 | 80,994.00 | 16,504.55 | 128.47 | 1.00 | 4.00 | 12.00 |
| UnitPrice_GBP | 1,007,913 | 4.07 | 2.10 | 1.25 | 0.00 | 25,111.09 | 25,111.09 | 2,543.23 | 50.43 | 1.25 | 2.10 | 4.13 |
| Revenue_per_line_GBP | 1,007,913 | 20.32 | 10.08 | 15 | 0.00 | 168,469.60 | 168,469.60 | 42,319.00 | 205.72 | 4.13 | 10.08 | 17.70 |
| Revenue_per_invoice_GBP | 40,077 | 510.92 | 302.22 | 15 | 0.19 | 168,469.60 | 168,469.41 | 2,197,299.61 | 1,482.33 | 149.75 | 302.22 | 493.40 |

### Pearson correlations (positive sales-line measures)

| Measure | Quantity | UnitPrice | Revenue |
| --- | --- | --- | --- |
| Quantity | 1.00 | -0.00 | 0.81 |
| UnitPrice | -0.00 | 1.00 | 0.25 |
| Revenue | 0.81 | 0.25 | 1.00 |

The positive-sales quantity/revenue Pearson correlation is **r = 0.807**. Revenue is arithmetically defined as quantity multiplied by unit price, so this association is partly mechanical. Correlation alone does not establish causal relationships between customer behavior, price and sales. Stock codes such as “Manual” and postage services also rank among high-revenue line items; treat the ranking as sales line items, not exclusively physical merchandise SKUs.

## Business insights and recommendations

1. **Prioritize the actual revenue leaders.** The top product above has the largest observed gross sales contribution. Use product-level rankings to prioritize in-stock availability and review replenishment—then validate margins and stock constraints, which are not present in this dataset.
2. **Plan around seasonality carefully.** Revenue peaks in November 2011; compare monthly and daily tables when planning seasonal campaigns and fulfillment capacity. Two historic years are not enough to establish a stable forecast.
3. **Protect valuable customer relationships.** Use the identified-customer rankings to understand high-value buyers and repeat purchase patterns, while acknowledging 22.76% missing customer IDs; improve capture/identity resolution before using customer-level KPIs operationally.
4. **Treat returns and cancellations as separate processes.** Monitor the separately measured cancellation and return indicators; investigate product, date and invoice patterns before attributing them to product defects or customer dissatisfaction.
5. **Investigate outliers; do not auto-delete them.** High line values may reflect wholesale purchases. Review flags alongside invoice, product and customer context before changing business records or summary metrics.
6. **Use country summaries with cost context.** Prioritize markets using revenue and customer data together with shipping cost, tax, service and margin data, none of which are included here.

## Limitations

The dataset is historical (2009–2011) and only represents recorded transactions. It contains no costs, inventory, marketing spend, delivery outcomes, customer demographics, profit margin or reason codes for returns/cancellations. Missing customer IDs restrict customer analytics. IQR outliers are statistical flags, not proof of errors. The observations are descriptive and do not establish causes.

## References

- Chen, D. (2019). [Online Retail II, UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/502/online+retail+ii). DOI: 10.24432/C5CG6D. Licensed CC BY 4.0.
- Pandas documentation: https://pandas.pydata.org/docs/
- NumPy documentation: https://numpy.org/doc/
- Matplotlib documentation: https://matplotlib.org/stable/
- Seaborn documentation: https://seaborn.pydata.org/

## Figures

![top 10 products by revenue](../outputs/visualizations/top_10_products_by_revenue.png)
![country wise sales](../outputs/visualizations/country_wise_sales.png)
![monthly revenue trend](../outputs/visualizations/monthly_revenue_trend.png)
![invoice revenue distribution](../outputs/visualizations/invoice_revenue_distribution.png)
![quantity distribution](../outputs/visualizations/quantity_distribution.png)
![quantity vs unit price](../outputs/visualizations/quantity_vs_unit_price.png)
![revenue outlier boxplot](../outputs/visualizations/revenue_outlier_boxplot.png)
![sales correlation heatmap](../outputs/visualizations/sales_correlation_heatmap.png)
![top 10 customers by revenue](../outputs/visualizations/top_10_customers_by_revenue.png)
![daily transaction trend](../outputs/visualizations/daily_transaction_trend.png)
