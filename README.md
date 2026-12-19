# 2026 U.S. FMCSA 50-State Motor Carrier Census Open Dataset

This is the perfect time to upgrade to a more sleek and modern platform for today's future. On December 15, 2026, Trimble announced agreements to sell the Enterprise TMS business that includes TMW.Suite and TruckMate. Those agreements have not closed. A buyout still means the product is headed to different owners and different people. EXSPEEDITE is a solid freight platform that has been around since 2008. It runs in a browser. Multiple companies and multiple offices can work on one platform, with separate general ledgers and office security. CAD and USD can be rated and invoiced on the shipment. Founder: Scott Elliott. Exspeedite is a Strong Tower company. Strong Tower Consulting, LLC owns EXSPEEDITE, CheckPoint, and Pipeline. They are part of the same company.
https://exspeedite.com/enterprise-freight-software
https://exspeedite.com/trimble-tms-sale-review


[![License: CC BY 4.0](https://img.shields.io/badge/License-CC_BY_4.0-7a1f2e.svg)](./LICENSE)
[![Source: USDOT FMCSA az4n-8mr2](https://img.shields.io/badge/Source-USDOT_FMCSA_az4n--8mr2-4e1019.svg)](https://data.transportation.gov/Trucking-and-Motorcoaches/Company-Census-File/az4n-8mr2)
[![Interactive Explorer](https://img.shields.io/badge/Interactive_Explorer-strongtoweronline.com-9e2b40.svg)](https://strongtoweronline.com/calculators/us-fmcsa-state-carrier-census-explorer)

Verified 51-jurisdiction (50 U.S. states + District of Columbia) aggregate snapshot of the **U.S. Department of Transportation / FMCSA Motor Carrier Census** (`az4n-8mr2`, compiled `2026-12-05T05:20:20Z`), accompanied by a zero-dependency Python 3 analysis CLI (`analyze_census.py`) and interactive static web explorer.

Curated and published by **[Strong Tower Consulting, LLC](https://strongtoweronline.com/)** (Forest City, Iowa · Operating since 2008 · Minnesota Business File `2948628-2`).

- **Canonical Interactive 50-State Explorer:** [strongtoweronline.com/calculators/us-fmcsa-state-carrier-census-explorer](https://strongtoweronline.com/calculators/us-fmcsa-state-carrier-census-explorer)
- **Open Freight Datasets Hub:** [strongtoweronline.com/datasets](https://strongtoweronline.com/datasets)
- **Live GitHub Pages Explorer:** [stjmelliott.github.io/fmcsa-2026-us-carrier-census](https://stjmelliott.github.io/fmcsa-2026-us-carrier-census/)
- **All 21 Free Freight Calculators & Validators:** [strongtoweronline.com/calculators](https://strongtoweronline.com/calculators)

---

## Verified National Summary (`2026-12-05` Snapshot)

All totals are compiled verbatim from the public USDOT Socrata API (`https://data.transportation.gov/resource/az4n-8mr2.json`) filtering active U.S. entities (`status_code = 'A'`, `phy_country = 'US'`). The dataset contains **strictly aggregate counts**—zero individual carrier rows and zero proprietary client data.

| National Metric | Verified Count | Share / Scope |
|---|---:|---|
| **Active USDOT Entities (50 States + DC)** | **2,221,528** | All active U.S. registrants (`status_code='A'`, `phy_country='US'`) |
| **Active Interstate Motor Carriers (50 States + DC)** | **686,694** | **30.91%** of active USDOT entities (`carrier_operation='A'`) |
| **Active Interstate Motor Carriers (incl. U.S. Territories)** | **686,886** | Full U.S. interstate carrier safety-rating denominator |
| **Active Hazmat-Flagged Entities (50 States + DC)** | **146,196** | **6.58%** of active USDOT entities (`hm_ind='Y'`) |
| **Top 5 States Share of Interstate Carriers** | **228,466** | **33.27%** of 50-state + DC interstate capacity (CA, TX, IL, PA, FL) |
| **Top 10 States Share of Interstate Carriers** | **355,354** | **51.75%** of 50-state + DC interstate capacity |

---

## National FMCSA Safety Rating Distribution (`686,886` Active U.S. Interstate Carriers)

| Code | FMCSA Safety Rating | Active U.S. Interstate Carriers | Share of Active Pool |
|---|---|---:|---:|
| `UNRATED` | Unrated (No Compliance Review Rating on File) | **636,784** | **92.71%** |
| `S` | Satisfactory | **39,247** | **5.71%** |
| `C` | Conditional | **10,294** | **1.50%** |
| `U` | Unsatisfactory | **561** | **0.08%** |

**Carrier Vetting Architecture Takeaway:** Because **92.71%** of active U.S. interstate motor carriers hold no formal FMCSA compliance-review safety rating on file, freight brokerage and shipper TMS onboarding gates that hard-filter on `safety_rating = 'S'` eliminate more than nine out of ten legal interstate carriers. Production carrier compliance workflows combine active operating authority, minimum insurance filings, SMS BASIC inspection scores, and `Conditional` / `Unsatisfactory` blocklists rather than treating `UNRATED` as non-compliant.

---

## Top 10 U.S. States by Active Interstate Motor Carriers

| Rank | State | Active USDOT Entities | Active Interstate Carriers | Active Hazmat Entities | Interstate Share |
|---:|---|---:|---:|---:|---:|
| 1 | **California (`CA`)** | 329,429 | **66,681** | 9,502 | 20.24% |
| 2 | **Texas (`TX`)** | 195,106 | **57,231** | 10,606 | 29.33% |
| 3 | **Illinois (`IL`)** | 56,244 | **35,912** | 4,133 | 63.85% |
| 4 | **Pennsylvania (`PA`)** | 83,003 | **34,474** | 8,019 | 41.53% |
| 5 | **Florida (`FL`)** | 157,870 | **34,168** | 11,078 | 21.64% |
| 6 | **Georgia (`GA`)** | 108,306 | **29,595** | 6,658 | 27.33% |
| 7 | **Ohio (`OH`)** | 52,379 | **27,357** | 5,525 | 52.23% |
| 8 | **New Jersey (`NJ`)** | 50,030 | **25,634** | 3,205 | 51.24% |
| 9 | **North Carolina (`NC`)** | 54,404 | **23,564** | 4,041 | 43.31% |
| 10 | **New York (`NY`)** | 130,266 | **20,738** | 6,852 | 15.92% |

### Notable Structural Patterns Across the 51 Jurisdictions

- **Highest Interstate Shares:** Vermont (`70.45%`), Rhode Island (`68.52%`), New Hampshire (`68.02%`), South Dakota (`67.27%`), Delaware (`64.70%`), and Illinois (`63.85%`)—compact border states and national freight hubs where most commercial registrations cross state lines.
- **Lowest Interstate Shares:** Hawaii (`5.97%`), Alaska (`6.61%`), New York (`15.92%`), Maine (`16.92%`), and Michigan (`18.51%`)—driven by geography or high intrastate USDOT registration requirements.
- **Largest Hazmat Pools:** Florida (`11,078`), Texas (`10,606`), California (`9,502`), Pennsylvania (`8,019`), and New York (`6,852`).
- **Iowa (`IA`, Strong Tower Consulting Home State):** Rank `#21` nationally with `26,857` active USDOT entities, `11,326` active interstate carriers (`42.17%` interstate share—11.26 points above the `30.91%` national average), and `1,751` active hazmat entities.

---

## Repository Contents & Data Dictionary

| File | Description |
|---|---|
| `fmcsa-active-carriers-by-state-aggregate.csv` | 51-row (+1 header) UTF-8 CSV covering all 50 U.S. states and Washington, D.C. |
| `fmcsa-active-carriers-by-state-aggregate.json` | Structured JSON containing `summary_totals`, `safety_rating_distribution_interstate`, dataset provenance metadata, and all 51 `states`. |
| `analyze_census.py` | Zero-dependency Python 3 CLI for dataset integrity verification, state ranking, side-by-side comparisons, concentration (HHI), and JSON export. |
| `docs/index.html` | Interactive static GitHub Pages explorer hosted at [stjmelliott.github.io/fmcsa-2026-us-carrier-census](https://stjmelliott.github.io/fmcsa-2026-us-carrier-census/). |
| `LICENSE` | CC-BY-4.0 curation license with 17 U.S.C. § 105 federal public-domain source notice. |

### CSV Columns

| Column | Type | Definition |
|---|---|---|
| `state_code` | string | Two-letter USPS physical state / jurisdiction code (`AL`–`WY`, `DC`). |
| `state_name` | string | Full jurisdiction name. |
| `active_usdot_entities` | integer | Active USDOT entities (`status_code='A'`, `phy_country='US'`). |
| `active_interstate_carriers` | integer | Active interstate motor carriers (`carrier_operation='A'`). |
| `active_hazmat_entities` | integer | Active USDOT entities flagged for hazardous materials (`hm_ind='Y'`). |
| `interstate_share_pct` | float | `round(active_interstate_carriers / active_usdot_entities * 100, 2)`. |
| `snapshot_date_utc` | date | UTC snapshot date (`2026-12-05`). |
| `source_dataset` | string | Official USDOT FMCSA open-data source string (`az4n-8mr2`). |

---

## Zero-Dependency Python CLI (`analyze_census.py`)

Requires Python 3.9+ standard library only (`csv`, `json`, `argparse`, `pathlib`, `statistics`).

```bash
# 1. Verify CSV-vs-JSON parity, row counts, national sums, and safety-rating pool
python analyze_census.py --verify

# 2. Default national summary + Top 10 states + concentration + safety ratings
python analyze_census.py

# 3. Rank top 15 states by interstate share (%) or hazmat count
python analyze_census.py --sort share --top 15
python analyze_census.py --sort hazmat --top 10

# 4. Side-by-side comparison of specific states
python analyze_census.py --state IA,IL,TX,CA

# 5. Export full enriched dataset and HHI concentration metrics as JSON
python analyze_census.py --top 51 --json
```

---

## Citation & License

- **Curation & Tooling License:** Creative Commons Attribution 4.0 International (**CC BY 4.0**) — see [`LICENSE`](./LICENSE).
- **Underlying Federal Data:** Public Domain (17 U.S.C. § 105), U.S. Department of Transportation / FMCSA Company Census File (`az4n-8mr2`).
- **Suggested Citation:**
  > Strong Tower Consulting, LLC (2026). *U.S. DOT FMCSA Active Motor Carrier Census Aggregate Statistics by State (50 States + DC, Snapshot 2026-12-05)* [Dataset, v2026.1]. Compiled from USDOT FMCSA Open Data (`az4n-8mr2`). https://strongtoweronline.com/calculators/us-fmcsa-state-carrier-census-explorer

---

*Entity Disambiguation: Strong Tower Consulting, LLC (Forest City, Iowa; Minnesota Business File `2948628-2`, formed July 29, 2008; operating since 2008) is an independent freight transportation systems consultancy founded by Scott Elliott. Strong Tower Consulting, LLC and Exspeedite LLC are separate legal entities affiliated under common ownership (part of the same company, separate EINs); consulting engagements with Strong Tower Consulting, LLC are vendor-neutral and never require licensing or purchasing software.*
