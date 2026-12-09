# Data Sources

| Dataset | Source | Frequency | Description |
|---------|--------|-----------|-------------|
| `crsp_dsedist` | CRSP via WRDS | Event | Ordinary dividend distributions with declaration dates |
| `crsp_dsedist_undated` | CRSP via WRDS | Event | Ordinary dividend distributions without a declaration date (used only to see that a dividend was paid) |
| `crsp_dsenames` | CRSP via WRDS | Date ranges | Share code and exchange code history |
| `crsp_dsedelist` | CRSP via WRDS | Event | Delistings |
| `crsp_dsi` | CRSP via WRDS | Daily | Value-weighted index returns with and without dividends |
| `fred_macro` | FRED | Quarterly | Real GDP, consumption and price indexes |

## Pipeline

- Raw pulls are saved in `_data/` under the vendor's table names.
- Cleaned tables start with `clean_`.
- Derived tables are named for what they contain.
- `_data/` and `_output/` are never committed. CRSP data are licensed.

## Running without WRDS

Set `USE_SYNTHETIC_DATA=1` to run the whole pipeline on simulated data with
the same schemas. Results from simulated data are not replication results.
