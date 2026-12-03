# Dataset source note

**Dataset:** Online Retail, donated by Daqing Chen to the UCI Machine Learning Repository.

**Source page:** https://archive.ics.uci.edu/dataset/352/online+retail

**Citation:** Chen, D. (2015). *Online Retail* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5BW33.

**License:** Creative Commons Attribution 4.0 International (CC BY 4.0).

**Fields used:** Invoice number, product code, product description, quantity, invoice date, unit price, customer ID, and country. Revenue is derived as quantity multiplied by unit price. The dashboard does not treat revenue as profit.

**Cleaning rules:** Remove cancellation invoices beginning with `C`; retain only positive quantities and unit prices; remove rows without a valid date, description, or country; preserve rows with missing customer IDs for sales aggregation while excluding them from customer counts.
