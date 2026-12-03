# How this BI dashboard works

## The data flow

`prepare_data.py` downloads the original UCI workbook, removes cancellation invoices and rows that are not positive sales, keeps the relevant columns, calculates `Revenue = Quantity × UnitPrice`, then saves a compressed CSV under `data/`. The app does not need internet access to read the included cleaned CSV.

In `app.py`, `load_data()` uses `@st.cache_data`. Streamlit caches the loaded DataFrame so the workbook-backed CSV is not read from disk again on every filter change. Paths are based on `Path(__file__).parent`, which works both on your laptop and on the cloud.

## What the sidebar filters do

The date range selects the transaction period. The country selector can include one or more countries; leaving it blank means all countries. The product search matches words in product descriptions without case sensitivity. The app combines these conditions into a Pandas Boolean mask and filters the rows.

If the result is empty, the app shows a warning and stops before trying to calculate KPIs or charts. This avoids confusing errors from empty data.

## How the KPIs and charts are calculated

- **Gross sales:** sum of each line's `Quantity × UnitPrice`, in pounds sterling.
- **Orders:** distinct invoice numbers.
- **Customers:** distinct non-missing customer IDs.
- **Units sold:** total quantity.
- **Average order value:** gross sales divided by distinct invoices.

KPI deltas compare the selected interval to the immediately preceding interval with the same number of calendar days, after applying the country/product filters. If the source has no records for that comparison window, no percentage delta is shown.

Plotly generates the monthly sales line, country comparison, product comparison, and order-level scatter chart. These visuals respond to all sidebar filters. The scatter plot samples at most 2,500 orders for responsiveness; the KPI totals still use every matching row.

The insight panel computes leading market/product and the latest month-to-month change from the filtered data. These are observations, not proof of why a trend occurred, so recommendations are phrased as areas to investigate.

## Important business limitation

This source dataset has no cost or profit field. Revenue must not be called profit, and a profit margin cannot be calculated from it. To analyze profit, join a trustworthy product-cost table before making pricing or margin recommendations.

## Run and submit

Open a terminal in this project folder, install `requirements.txt`, then run `streamlit run app.py`. To submit online, push the repository to your GitHub account and select `app.py` when creating a Streamlit Community Cloud app. A public URL is created by Streamlit after deployment; it is not included here because deployment must be done through your own authenticated GitHub/Streamlit accounts.
