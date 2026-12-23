# Raw data provenance

`online_retail_II.xlsx` is the original workbook extracted from the user-provided `pasted_file_XwgSB4_online+retail+ii.zip`. It is included unchanged as the primary source for this project.

- **Official source:** [UCI Machine Learning Repository — Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii)
- **Creator:** Daqing Chen
- **Dataset:** two years of transaction records (UCI states 1 December 2009 through 9 December 2011) for a UK-registered, non-store online retailer selling mostly unique all-occasion giftware; many customers are wholesalers.
- **Workbook sheets:** `Year 2009-2010` and `Year 2010-2011`.
- **UCI record size:** 1,067,371 rows and eight transaction fields across the two sheets.
- **License:** Creative Commons Attribution 4.0 International (CC BY 4.0). Attribute the source to Daqing Chen and UCI Machine Learning Repository; retain the dataset license terms when redistributing.
- **DOI:** https://doi.org/10.24432/C5CG6D

The raw file is treated as immutable. Re-run the pipeline to produce a separate cleaned CSV under `data/processed/`; cancellations, negative quantities, missing Customer IDs and potential outliers are retained or flagged according to the documented cleaning policy.
