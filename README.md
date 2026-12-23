# E-Commerce Sales and Customer Behaviour Analysis Using Python

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/) [![UCI Dataset](https://img.shields.io/badge/Data-UCI%20Online%20Retail%20II-blue)](https://archive.ics.uci.edu/dataset/502/online+retail+ii) [![License](https://img.shields.io/badge/Code-MIT-green.svg)](LICENSE) [![Full data](https://img.shields.io/badge/Analysis-full%20dataset-success)](#analysis-scope)

A reproducible, end-to-end data analytics project using the **attached UCI Online Retail II dataset**. It explores more than one million historical transaction lines to understand sales performance, product demand, customer behavior, seasonality, returns/cancellations, and country-level revenue. The project includes reusable Python modules, four executed Jupyter notebooks, full cleaned data, ten visualizations, quality/statistical exports, and an evidence-based business report.

> **Scope and caution:** All rows from both source workbook sheets are analyzed; no sampled subset is used for final business conclusions. This is historical descriptive analysis (December 2009–December 2011), not a current-market forecast or causal study.

## Business problem

A non-store online retailer needs a clear view of what it sold, where and when it sold, which customers and product codes contributed to recorded sales, and how cancellations and negative-quantity lines affect interpretation. This project demonstrates a defensible analytics workflow while explicitly distinguishing completed positive sales from cancellations and potential returns/adjustments.

## Objectives

1. Identify and document a real-world dataset and its business context.
2. Explore the full dataset's structure, types, distributions, missingness, duplicates, unique values, and relationships.
3. Clean transaction records conservatively, preserving returns/cancellations and retaining the source unchanged.
4. Analyze sales, products, customers, countries, time patterns, descriptive statistics, outliers, and correlations.
5. Create clear Matplotlib/Seaborn visualizations.
6. Translate actual computed results into recommendations while avoiding unsupported causal claims.

## Dataset source, provenance, and business context

**Online Retail II** is from the [UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/502/online+retail+ii), contributed by Daqing Chen and licensed **CC BY 4.0**. UCI describes transactions from a UK-registered, non-store online retailer that primarily sold unique all-occasion giftware; many customers were wholesalers. The dataset covers **1 December 2009 through 9 December 2011** and contains two yearly Excel sheets.

The raw workbook supplied with this project is `data/raw/online_retail_II.xlsx` (45.6 MB). The two sheets contain **1,067,371 rows** and eight source fields. `data/raw/README.md` records provenance and attribution. The processed CSV removes exact duplicate transaction lines but retains cancellation, return-candidate, missing-customer and unusual-price/quantity records, with explicit flags.

| Source field | Meaning | Analytical handling |
|---|---|---|
| `Invoice` → `InvoiceNo` | Invoice/transaction identifier; a leading `C` denotes cancellation | Text identifier; cancellation flag added |
| `StockCode` | Product/item identifier | Text identifier; preserved |
| `Description` | Product description | Whitespace normalized; missing values retained |
| `Quantity` | Quantity on invoice line | Numeric; negative quantities retained as return/adjustment candidates |
| `InvoiceDate` | Date and time transaction was generated | Converted to datetime |
| `Price` → `UnitPrice` | Unit price in pounds sterling | Numeric; zero/negative values retained and flagged |
| `Customer ID` → `CustomerID` | Customer identifier | Nullable integer; missing values retained |
| `Country` | Customer country of residence | Whitespace normalized; retained as geography |

## Analysis scope and key findings

The full-data pipeline loaded **1,067,371 rows**, removed **34,335 exact duplicates**, and saved **1,033,036 cleaned rows**. Gross positive-sales revenue is defined as `Quantity × UnitPrice` only on non-cancelled lines with positive quantity and positive unit price.

- Gross positive-sales revenue: **£20,476,260.45** across **40,077** distinct invoices and **11,205,148** units.
- **United Kingdom** is the largest market in recorded positive-sales revenue (**£17,410,196.12**).
- Peak month is **November 2011** (**£1,503,866.78**); Thursday has the highest recorded weekday revenue in this period.
- Highest revenue stock-code line item is **M / Manual** (**£339,241.29**). The top ranks also include postage/service codes; interpret these as stock-code line items, not exclusively physical merchandise.
- Highest quantity item is **WORLD WAR 2 GLIDERS ASSTD DESIGNS** (**106,139 units**). At least one extreme bulk line materially contributes, so review the invoice before treating unit demand as typical.
- **22.76%** of cleaned rows have a missing Customer ID. Among identified positive-sales customers, **72.39%** have multiple distinct invoices; missing IDs limit completeness.
- **8,292** cancellation invoices are retained, covering **19,104** lines; negative cancellation line value is **£1,462,424.18** in absolute recorded-price terms.
- There are **3,393** negative-quantity lines outside cancellation invoices. In this attached file all have zero or missing unit prices, so their monetary value cannot be inferred; the report does **not** invent a return valuation or net sales after returns.
- The IQR rule flags **84,954** positive-sales line revenues above the £38.06 upper fence. These are flagged, not deleted; legitimate wholesale behavior may produce extreme values.

Detailed tables and definitions are in [`reports/final_analysis_report.md`](reports/final_analysis_report.md) and `outputs/reports/`.

## Cleaning methodology

- Load the two workbook sheets sequentially to moderate peak workbook memory; concatenate all source rows.
- Remove exact duplicates on the eight original transaction fields only. Keep the original workbook unchanged.
- Normalize invoice/stock identifiers and trim repeated whitespace in text.
- Parse invoice timestamps; cast quantities/prices to numeric and customer IDs to nullable integers.
- Add explicit `IsCancelled`, `IsReturn`, `IsZeroQuantity`, `IsInvalidQuantity`, `IsZeroOrNegativePrice`, and `IsPositiveSale` flags.
- Calculate line `Revenue` for signed records, but use only `IsPositiveSale` rows in gross-sales rankings.
- Flag IQR outliers for positive-sale quantity, unit price and line revenue. Outlier flags never delete business records.
- Preserve missing Customer IDs and missing descriptions; exclude unknown IDs only from customer-specific grouping, not the transaction dataset.

The exact counts and IQR bounds are exported to `reports/data_quality_summary.json` and `outputs/reports/quality_and_kpi_summary.json`.

## Project workflow and notebooks

1. [`01_data_exploration.ipynb`](notebooks/01_data_exploration.ipynb): load both source sheets, inspect dimensions/columns/types, missingness, duplicates, unique values, statistics, distributions and raw relationships.
2. [`02_data_cleaning.ipynb`](notebooks/02_data_cleaning.ipynb): document transformations and validate preservation of cancellations, negative quantities and missing customer identifiers.
3. [`03_exploratory_data_analysis.ipynb`](notebooks/03_exploratory_data_analysis.ipynb): compute sales, product, customer, country, time and statistical summaries; export all ten charts.
4. [`04_business_insights.ipynb`](notebooks/04_business_insights.ipynb): present computed facts, recommendations, limits and non-causal interpretation.

## Visualizations

All charts are generated from the full dataset and saved under `outputs/visualizations/`.

![Top 10 products by revenue](outputs/visualizations/top_10_products_by_revenue.png)

![Country-wise sales](outputs/visualizations/country_wise_sales.png)

![Monthly revenue trend](outputs/visualizations/monthly_revenue_trend.png)

![Invoice revenue distribution](outputs/visualizations/invoice_revenue_distribution.png)

![Quantity distribution](outputs/visualizations/quantity_distribution.png)

![Quantity versus unit price](outputs/visualizations/quantity_vs_unit_price.png)

![Revenue outlier box plot](outputs/visualizations/revenue_outlier_boxplot.png)

![Sales correlation heatmap](outputs/visualizations/sales_correlation_heatmap.png)

![Top customers by revenue](outputs/visualizations/top_10_customers_by_revenue.png)

![Daily transaction trend](outputs/visualizations/daily_transaction_trend.png)

## Statistical analysis and interpretation

The report includes mean, median, mode, minimum, maximum, range, sample variance, sample standard deviation, quartiles, and Pearson correlation for positive-sales line quantities, unit prices, line revenues, and invoice revenues. The quantity/revenue correlation is partly mechanical because revenue is quantity multiplied by unit price. Correlation does not establish causation.

Gross positive-sales revenue is reported separately from cancellations and negative-quantity candidates. Refund/return amount cannot be estimated for negative-quantity lines with zero or missing prices. Cancellation line values are an accounting indicator from recorded quantities/prices—not a verified refund/cost measure.

## Business recommendations

1. Use product ranks to inform replenishment only after separating merchandise from postage, manual, adjustment and other service codes and checking current stock/margins.
2. Use the observed November peak as a seasonal planning hypothesis, not a forecast; validate across more recent and additional years.
3. Improve customer-ID capture and identity resolution before using repeat-purchase or customer-lifetime measures operationally.
4. Track cancellations separately from return candidates and collect reason/refund data to quantify their actual business impact.
5. Investigate IQR outliers with invoice and customer context; do not automatically exclude possible wholesale orders.
6. Assess country opportunities with shipping, service, tax and margin data, which are not supplied in this workbook.

## Technologies

Python 3.10+, Pandas, NumPy, Matplotlib, Seaborn, OpenPyXL, Jupyter Notebook/JupyterLab, IPython, and pytest.

## Installation

The original workbook and full cleaned CSV are stored with [Git Large File Storage (LFS)](https://docs.github.com/repositories/working-with-files/managing-large-files/about-git-large-file-storage). Install Git LFS before cloning, then fetch the data objects with `git lfs pull`; without LFS, these paths remain small pointer files. GitHub's current documentation lists a 2 GiB maximum per LFS file on GitHub Free/Pro and 10 GiB included storage and bandwidth; account quotas and billing terms can change.

```bash
git lfs install
git clone https://github.com/prathamsalunke828/E-Commerce-Sales-and-Customer-Behaviour-Analysis-Using-Python.git
cd E-Commerce-Sales-and-Customer-Behaviour-Analysis-Using-Python
git lfs pull
python -m venv .venv
# macOS/Linux
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Confirm the dependencies import correctly:

```bash
python -c "import pandas,numpy,matplotlib,seaborn,openpyxl; print('Pandas',pandas.__version__,'NumPy',numpy.__version__,'Matplotlib',matplotlib.__version__,'Seaborn',seaborn.__version__,'OpenPyXL',openpyxl.__version__)"
```

The complete workbook is included at `data/raw/online_retail_II.xlsx`. For memory-constrained machines, allow several GB of RAM; the loader reads the workbook sheets sequentially and the project does not sample the data.

## Run the full project

From the repository root:

```bash
python -m src.run_analysis
pytest -q
```

To open the notebooks:

```bash
jupyter lab
# or
jupyter notebook
```

Run notebooks 01 → 02 → 03 → 04. Notebook 02 creates `data/processed/cleaned_retail_data.csv`; notebooks 03 and 04 use that full cleaned file. All notebooks were executed successfully in sequence for this release.

## Folder structure

```text
ecommerce-sales-customer-behavior-analysis/
├── data/
│   ├── raw/online_retail_II.xlsx
│   ├── raw/README.md
│   └── processed/cleaned_retail_data.csv
├── notebooks/
│   ├── 01_data_exploration.ipynb
│   ├── 02_data_cleaning.ipynb
│   ├── 03_exploratory_data_analysis.ipynb
│   └── 04_business_insights.ipynb
├── src/
│   ├── data_loader.py
│   ├── data_cleaning.py
│   ├── sales_analysis.py
│   ├── customer_analysis.py
│   ├── product_analysis.py
│   ├── country_analysis.py
│   ├── visualization.py
│   └── run_analysis.py
├── outputs/
│   ├── visualizations/  # ten PNG charts
│   └── reports/         # computed tables and JSON summaries
├── reports/
│   ├── final_analysis_report.md
│   └── data_quality_summary.json
├── tests/
├── README.md
├── requirements.txt
├── .gitignore
└── LICENSE
```

## Limitations and future work

These historical transactions do not include costs, margins, marketing, delivery outcomes, refund reasons, or customer demographics. Missing customer identifiers restrict customer-level metrics. The 2009–2011 trends should not be assumed to represent today's retail market. Future work: integrate costs and inventory, add return/cancellation reason data, compare cohorts and retention over time, validate seasonality on later years, and incorporate uncertainty/margin analysis.

## References and licensing

- Chen, D. (2019). [Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii), UCI Machine Learning Repository. DOI: [10.24432/C5CG6D](https://doi.org/10.24432/C5CG6D). Dataset license: **CC BY 4.0**; attribution is provided in `data/raw/README.md`.
- Project source code and documentation: MIT License (see `LICENSE`). The MIT license does not replace or change the dataset's CC BY 4.0 terms.
