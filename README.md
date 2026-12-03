# Online Retail Executive BI Dashboard

A Streamlit + Plotly dashboard for exploring real retail transactions from the UCI Machine Learning Repository. It includes five KPI cards, three interactive filters, four visual analyses, an automated insight panel, transaction detail preview, and filtered CSV export.

## Dataset and attribution

The project uses **Online Retail** by Daqing Chen, from the [UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/352/online+retail), DOI [10.24432/C5BW33](https://doi.org/10.24432/C5BW33). UCI describes 541,909 transaction records from a UK-based online retailer during December 2010–December 2011. The dataset is licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). This project uses GBP, the currency represented by the source's unit prices.

The original dataset contains transaction date, invoice, product, quantity, unit price, customer ID, and country. It does **not** contain cost or profit. This dashboard therefore reports sales, not profit or margin. It also does not invent product categories.

`data/online_retail_clean.csv.gz` is a cleaned positive-sales extract. It excludes cancellation invoices (invoice numbers beginning with `C`), non-positive quantities/prices, and rows missing date, product description, or country. Rows with missing customer IDs remain in sales totals but do not count toward distinct customers. `Revenue` is calculated as `Quantity × UnitPrice`.

## Dashboard features

- Filters for order-date range, country, and product-description text.
- Gross sales, orders, customers, units sold, and average order value KPIs. Deltas compare the selected window with the immediately preceding interval of equal length when the source contains prior-period data.
- Interactive monthly sales trend, top-country and top-product comparisons, and an order-size-versus-sales relationship chart.
- Automated observations based on the filtered data and a downloadable filtered CSV.
- Empty-state handling and relative file paths for local/cloud deployment.

## Run locally

Python 3.10 or later is recommended.

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

The cleaned dataset is included. If you need to regenerate it, run `python prepare_data.py`; the script downloads the original workbook from UCI, applies the documented cleaning rules, and writes a compressed CSV in `data/`.

## Deploy on Streamlit Community Cloud

1. Create a GitHub repository and push this project. Keep `data/online_retail_clean.csv.gz` in the repository; it is compressed and designed to remain below GitHub's 100 MB per-file limit.
2. Open [Streamlit Community Cloud](https://share.streamlit.io/) and sign in with GitHub.
3. Choose **Create app**, select the repository and `main` branch, set the entry point to `app.py`, and deploy.
4. Open the app's public URL and test the filters, CSV download, and mobile layout.

Example Git commands (replace the URL with your own repository):

```bash
git init
git branch -M main
git add .
git commit -m "feat: build online retail executive BI dashboard"
git remote add origin https://github.com/<your-user>/<your-repo>.git
git push -u origin main
```

## Business recommendations to investigate

Use the live filters to check whether sales concentration in a leading country or product persists across multiple months. If it does, review inventory coverage and fulfillment readiness for those high-contribution items and markets. Compare month-to-month sales before shifting marketing or inventory, because the final month in this dataset may be incomplete. The source has no profit or cost fields, so pricing and margin recommendations require additional cost data.


## Live Dashboard

[Open the live dashboard](https://online-retail-bi-dashboard-szuokxpqbzwempjwsyqtwc.streamlit.app/)

### Screenshots

![Dashboard screenshot 1](dashboard-screenshot.png)

![Dashboard screenshot 2](dashboard-screenshot-2.png)


## Suggested repository contents

```text
.
├── app.py
├── data/online_retail_clean.csv.gz
├── .streamlit/config.toml
├── .gitignore
├── prepare_data.py
├── requirements.txt
└── README.md
```
