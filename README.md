# Shwapno Business Performance Dashboard

A Next.js dashboard built from two daily workbooks in `..\1. SALES FILE`:
**Business Performance Report.xlsx** and **Day Wise Sales GP Trend Report.xlsx**, plus the value adj workbooks
**Day Wise Val Adj.xlsx** and **Day Wise Val Adj SPLY.xlsx** in `..\..\val adj\autmation for day wise val adj`.

- **Overview**: sales, target achievement, footfall, basket size and GP, plus division charts and target by leader or zonal manager
- **Category heads**: growth by category role and responsible head, with the responsible persons behind each head (SPLY). Above the Head detail table, Head, CRP and Category dropdowns narrow it the same way as on Day wise sales (CRP and Category are available for all stores and same stores on SPLY); footfall and basket are hidden when a CRP or category is chosen. For all stores and same stores, this month and SPLY come from the day-wise file, and the KPIs and the Total row are the day-wise total for every head, so they match Day wise sales; other store groups and SPLM use the Business Performance Report
- **Day wise sales**: each day of the month against the same day last year or the same day last month (Compare with), for sales, GPV and GP+OI%, filtered by period (month to date, one day, or a date range picked with From and To), store group (all stores or same stores), store type (own and franchise, own, or franchise), category head, CRP and category (level 3); plus a detail by division, head, CRP and category level 3 that follows the same filters. Footfall and basket are hidden when a CRP or category is chosen, because a bill with items from several categories would be counted more than once
- **Outlets & targets**: about 1,000 outlets with target vs achievement, search and filters

Numbers are shown the same way on every tab. Money is always in crore with two decimals (`12.34 Cr`); an amount under half a lakh reads `0.00 Cr`. Footfall, basket and other counts are plain numbers, and percentages have two decimals (`0.00%`). Excel downloads keep the full numbers. The detail table on Day wise sales lists COMPANY GOODS, PACKED COMMODITY, LOOSE COMMODITY, FRESH PRODUCE, GENERAL MERCHANDISE and LIFESTYLE in that order; its grand total covers every division.

The Overview, Category heads and Outlets tabs can be compared with **SPLY** (same period last year) or **SPLM** (same period last month). The Day wise sales tab compares each day with the same day last year.

## Daily update

1. Replace `..\1. SALES FILE\Business Performance Report.xlsx` and `..\1. SALES FILE\Day Wise Sales GP Trend Report.xlsx` with the new files. Keep `Day Wise Val Adj.xlsx` and `Day Wise Val Adj SPLY.xlsx` in `..\..\val adj\autmation for day wise val adj` up to date as well, because GP+OI comes from them.
2. Double-click **`update.bat`**.

`update.bat` runs `scripts/extract.py` and `scripts/extract_daily.py`, which read the workbooks' values into:

- `data/months/YYYY-MM.json`: one snapshot per month. It's overwritten each day while the month is open, so the last day becomes the month's final report.
- `data/months/index.json`: the list of months, used by the Overview's month selector.
- `data/report.json`: a copy of the latest month, used by the other tabs.
- `data/daily.json`: each day of the month and the same day last year (sales, GPV, value adj, footfall), for all stores and same stores, each also for own and franchise stores, per category head and in total. Overwritten each run.
- `data/daily-detail.json`: the detail rows (division, head, CRP, category level 3) with each day's sales, GPV and value adj, for all stores and same stores. Loaded only when the Day wise sales tab is opened. Rows with no division in the day-wise report are left out; their sales are small and the page shows any gap to the total as its own line. Footfall is on the category rows only, because a bill can hold several categories and the rows do not add up. The same file holds footfall that is exact at the other levels: `crpFfGroups` (each person under each head, from the "2 Day x Div x Head x CRP" sheet) and `divFfGroups` (each division, from "4 Day x Division"). The divisions and the persons under a head do not add up either, so each is shown on its own row.

The day-wise report gives sales, GP% and footfall, with no value adj. `extract_daily.py` works out:

- GPV = sales × GP%, the workbook's own formula.
- Value adj per division, category level 3, head and CRP from `Day Wise Val Adj.xlsx` (this month) and `Day Wise Val Adj SPLY.xlsx` (last year, looked up by the SPLY date). Same stores use the SPLY SAME OWN and SPLY SAME FRAN columns.
- GP+OI = GPV + value adj, so GP+OI% = GP% + value adj / sales.

The report has no category role for each head, so the role comes from the monthly report (`data/report.json`); a head that report does not list takes the role of its division. The day-wise report calls the LIFESTYLE head "Ms. Adiba"; it is shown as Md. Hasib-Ul-Alam, as in the monthly report.

Value adj on CRPs with no head ("Unmapped") is in the totals and in the detail rows under head "Unmapped", but not in the head rows, which list only the named heads.

`update.bat` then commits and pushes the `data` folder. The GitHub Actions workflow (`.github/workflows/pages.yml`) rebuilds the site and publishes it to
**https://kaziradin.github.io/SHWAPNO_SALES_REPORT/**.

The Overview reads the monthly snapshots. Its filters are Month, Store group, and vs SPLY / vs SPLM.

GitHub Pages must be set to **Settings → Pages → Source: GitHub Actions**. With "Deploy from a branch", GitHub also publishes this README to the same address and can overwrite the dashboard.

## Where it is published

Every push goes to two repos: **kaziradin/SHWAPNO_SALES_REPORT** and **Shwapno-AI/bpr**. Each publishes the site with GitHub Pages (https://kaziradin.github.io/SHWAPNO_SALES_REPORT/ and https://shwapno-ai.github.io/bpr/), and either can also run on Coolify.

## Deploy on Coolify

The repo has a `Dockerfile` (it builds the static site with Node 22 and serves `out/` with nginx on port 80), an `nginx.conf` and a `.dockerignore`.

1. In Coolify: **+ New → Application → Public or Private Repository** (GitHub App or deploy key for a private repo), and choose `Shwapno-AI/bpr` or `kaziradin/SHWAPNO_SALES_REPORT`, branch `main`.
2. **Build pack: Dockerfile** (file `/Dockerfile`, base directory `/`).
3. **Ports exposes: 80**. Add the domain you want under **Domains**; Coolify issues the HTTPS certificate.
4. Turn on **Auto deploy** (webhook), so each push, including each `update.bat` data update, rebuilds the site.

The site is served at the root of its domain. Only if it must sit under a path (for example `/bpr`), set the build argument `NEXT_BASE_PATH=/bpr`.

## Local development

```bash
python scripts/extract.py        # Business Performance Report -> data/months, data/report.json
python scripts/extract_daily.py  # Day wise Sales GP Trend -> data/daily.json
npm install
npm run dev                 # http://localhost:3000
npm run build               # static export in out/
```

The extractor reads the sheets `SPLY`, `SPLM`, `SPLY -CAT HEAD WISE`, `SPLM-CAT HEAD WISE`,
`Outlet Target - OPS`, `Outlet(SPLY)`, `Outlet(SPLM)` and `CAT 3 Responsible Person Wise`.
If any of those sheets is renamed, update `scripts/extract.py`.

## Automatic retry of Coolify deployments

Coolify tries each deployment once. `.github/workflows/coolify-retry.yml` (runs in Shwapno-AI/bpr only) watches the
deployment of each push and restarts it up to three times if it fails. It does nothing until these repository secrets
are set in Settings > Secrets and variables > Actions:

- `COOLIFY_URL`: the address of the Coolify panel (it must be reachable from the internet, with the API enabled)
- `COOLIFY_TOKEN`: a Coolify API token with the read and deploy permissions
- `COOLIFY_APP_UUID`: the application's id (the last part of its address in Coolify)
