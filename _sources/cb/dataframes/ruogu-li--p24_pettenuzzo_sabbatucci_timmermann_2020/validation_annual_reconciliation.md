# Dataframe: `ruogu-li/p24_pettenuzzo_sabbatucci_timmermann_2020:validation_annual_reconciliation` - Bottom-up against top-down dividends, by year


```{raw} html
<p class="cb-freshness">Data updated <time class="cb-relative-time" datetime="2026-12-09T14:17:37+00:00" title="2026-12-09 14:17 UTC">2026-12-09</time></p>
```


Built from daily_dividend_growth_calendar and crsp_topdown_daily by src/validate_data.py. Columns: year, bottom_up, top_down, ratio, bottom_up_growth, top_down_growth.


## DataFrame Glimpse

```text
Rows: 52
Columns: 6
$ year             <i32> 1973, 1974, 1975, 1976, 1977
$ bottom_up        <f64> 24992718045.79, 27114805893.64, 28675800729.62, 32466039892.04, 38375963250.31
$ top_down         <f64> 26377336780.043, 28489192355.526016, 29724360813.912, 33645945866.862, 39322712910.291
$ ratio            <f64> 0.9475072579995794, 0.951757619354926, 0.964723881167489, 0.9649317044172, 0.97592359250134
$ bottom_up_growth <f64> null, 0.0814954173633602, 0.055973665303195475, 0.1241410296840968, 0.16723668995688712
$ top_down_growth  <f64> null, 0.07701961359151, 0.042442139270363555, 0.12392563036406656, 0.155909719189733


```



## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Dataframe `ruogu-li/p24_pettenuzzo_sabbatucci_timmermann_2020:validation_annual_reconciliation`, of pipeline `ruogu-li/p24_pettenuzzo_sabbatucci_timmermann_2020`     |
| Where                          | `./_data/validation_annual_reconciliation.parquet`                                                                 |
| Content                        | `sha256:c24a4badd03599d10b2b85a1ba2bdc3001f1e89bcfcd7ec51544e8fc4151e67d` · 6,610 bytes · 52 rows · 6 columns                                                               |
| Built by                       | `doit` in `ruogu-li/p24_pettenuzzo_sabbatucci_timmermann_2020`                                 |
| Series                         | 6 columns documented                                             |





## Dataframe Manifest

| Dataframe Name                 | Bottom-up against top-down dividends, by year                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [validation_annual_reconciliation](../ruogu-li--p24_pettenuzzo_sabbatucci_timmermann_2020/validation_annual_reconciliation.md)                                       |
| Sources                        | CRSP                                          |
| Tags                           | Validation                                             |
| Dataframe Path                 | `./_data/validation_annual_reconciliation.parquet`                                                        |


**Linked Charts:**

- None


## Pipeline Manifest

| Pipeline Name                   | p24_pettenuzzo_sabbatucci_timmermann_2020                       |
|---------------------------------|--------------------------------------------------------|
| Pipeline ID                     | [ruogu-li/p24_pettenuzzo_sabbatucci_timmermann_2020](../../../index.md)              |
| Maintainer                      | Gaoyuan Li, Bowen Gong, Chenqi Wang               |
| Contributors                    | Gaoyuan Li, Bowen Gong, Chenqi Wang |
| Repository                     | https://github.com/RUOGU-LI/p24_pettenuzzo_sabbatucci_timmermann_2020                  |
| Pipeline Web Page               | <a href="https://ruogu-li.github.io/p24_pettenuzzo_sabbatucci_timmermann_2020/">Pipeline Web Page</a> |
| OS Compatibility                | Windows, Linux, macOS |
| Linked Dataframes               |  [ruogu-li/p24_pettenuzzo_sabbatucci_timmermann_2020:clean_dividend_declarations](../../dataframes/ruogu-li--p24_pettenuzzo_sabbatucci_timmermann_2020/clean_dividend_declarations.md)<br>  [ruogu-li/p24_pettenuzzo_sabbatucci_timmermann_2020:clean_dividend_events](../../dataframes/ruogu-li--p24_pettenuzzo_sabbatucci_timmermann_2020/clean_dividend_events.md)<br>  [ruogu-li/p24_pettenuzzo_sabbatucci_timmermann_2020:clean_dividend_ex_dates](../../dataframes/ruogu-li--p24_pettenuzzo_sabbatucci_timmermann_2020/clean_dividend_ex_dates.md)<br>  [ruogu-li/p24_pettenuzzo_sabbatucci_timmermann_2020:clean_macro_quarterly](../../dataframes/ruogu-li--p24_pettenuzzo_sabbatucci_timmermann_2020/clean_macro_quarterly.md)<br>  [ruogu-li/p24_pettenuzzo_sabbatucci_timmermann_2020:crsp_dsedelist](../../dataframes/ruogu-li--p24_pettenuzzo_sabbatucci_timmermann_2020/crsp_dsedelist.md)<br>  [ruogu-li/p24_pettenuzzo_sabbatucci_timmermann_2020:crsp_dsedist](../../dataframes/ruogu-li--p24_pettenuzzo_sabbatucci_timmermann_2020/crsp_dsedist.md)<br>  [ruogu-li/p24_pettenuzzo_sabbatucci_timmermann_2020:crsp_dsedist_undated](../../dataframes/ruogu-li--p24_pettenuzzo_sabbatucci_timmermann_2020/crsp_dsedist_undated.md)<br>  [ruogu-li/p24_pettenuzzo_sabbatucci_timmermann_2020:crsp_dsenames](../../dataframes/ruogu-li--p24_pettenuzzo_sabbatucci_timmermann_2020/crsp_dsenames.md)<br>  [ruogu-li/p24_pettenuzzo_sabbatucci_timmermann_2020:crsp_dsi](../../dataframes/ruogu-li--p24_pettenuzzo_sabbatucci_timmermann_2020/crsp_dsi.md)<br>  [ruogu-li/p24_pettenuzzo_sabbatucci_timmermann_2020:crsp_topdown_daily](../../dataframes/ruogu-li--p24_pettenuzzo_sabbatucci_timmermann_2020/crsp_topdown_daily.md)<br>  [ruogu-li/p24_pettenuzzo_sabbatucci_timmermann_2020:daily_dividend_growth](../../dataframes/ruogu-li--p24_pettenuzzo_sabbatucci_timmermann_2020/daily_dividend_growth.md)<br>  [ruogu-li/p24_pettenuzzo_sabbatucci_timmermann_2020:daily_dividend_growth_calendar](../../dataframes/ruogu-li--p24_pettenuzzo_sabbatucci_timmermann_2020/daily_dividend_growth_calendar.md)<br>  [ruogu-li/p24_pettenuzzo_sabbatucci_timmermann_2020:daily_dividend_growth_extensive](../../dataframes/ruogu-li--p24_pettenuzzo_sabbatucci_timmermann_2020/daily_dividend_growth_extensive.md)<br>  [ruogu-li/p24_pettenuzzo_sabbatucci_timmermann_2020:dividend_expectations](../../dataframes/ruogu-li--p24_pettenuzzo_sabbatucci_timmermann_2020/dividend_expectations.md)<br>  [ruogu-li/p24_pettenuzzo_sabbatucci_timmermann_2020:dividend_filter_counts](../../dataframes/ruogu-li--p24_pettenuzzo_sabbatucci_timmermann_2020/dividend_filter_counts.md)<br>  [ruogu-li/p24_pettenuzzo_sabbatucci_timmermann_2020:extension_oos_forecasts](../../dataframes/ruogu-li--p24_pettenuzzo_sabbatucci_timmermann_2020/extension_oos_forecasts.md)<br>  [ruogu-li/p24_pettenuzzo_sabbatucci_timmermann_2020:extension_oos_results](../../dataframes/ruogu-li--p24_pettenuzzo_sabbatucci_timmermann_2020/extension_oos_results.md)<br>  [ruogu-li/p24_pettenuzzo_sabbatucci_timmermann_2020:extension_oos_robustness](../../dataframes/ruogu-li--p24_pettenuzzo_sabbatucci_timmermann_2020/extension_oos_robustness.md)<br>  [ruogu-li/p24_pettenuzzo_sabbatucci_timmermann_2020:extension_regression_results](../../dataframes/ruogu-li--p24_pettenuzzo_sabbatucci_timmermann_2020/extension_regression_results.md)<br>  [ruogu-li/p24_pettenuzzo_sabbatucci_timmermann_2020:extension_scorecard](../../dataframes/ruogu-li--p24_pettenuzzo_sabbatucci_timmermann_2020/extension_scorecard.md)<br>  [ruogu-li/p24_pettenuzzo_sabbatucci_timmermann_2020:extensive_margin_index_quarterly](../../dataframes/ruogu-li--p24_pettenuzzo_sabbatucci_timmermann_2020/extensive_margin_index_quarterly.md)<br>  [ruogu-li/p24_pettenuzzo_sabbatucci_timmermann_2020:fred_macro](../../dataframes/ruogu-li--p24_pettenuzzo_sabbatucci_timmermann_2020/fred_macro.md)<br>  [ruogu-li/p24_pettenuzzo_sabbatucci_timmermann_2020:initiation_events](../../dataframes/ruogu-li--p24_pettenuzzo_sabbatucci_timmermann_2020/initiation_events.md)<br>  [ruogu-li/p24_pettenuzzo_sabbatucci_timmermann_2020:matched_dividend_events](../../dataframes/ruogu-li--p24_pettenuzzo_sabbatucci_timmermann_2020/matched_dividend_events.md)<br>  [ruogu-li/p24_pettenuzzo_sabbatucci_timmermann_2020:omission_events](../../dataframes/ruogu-li--p24_pettenuzzo_sabbatucci_timmermann_2020/omission_events.md)<br>  [ruogu-li/p24_pettenuzzo_sabbatucci_timmermann_2020:persistent_component](../../dataframes/ruogu-li--p24_pettenuzzo_sabbatucci_timmermann_2020/persistent_component.md)<br>  [ruogu-li/p24_pettenuzzo_sabbatucci_timmermann_2020:persistent_component_extensive](../../dataframes/ruogu-li--p24_pettenuzzo_sabbatucci_timmermann_2020/persistent_component_extensive.md)<br>  [ruogu-li/p24_pettenuzzo_sabbatucci_timmermann_2020:persistent_component_extensive_params](../../dataframes/ruogu-li--p24_pettenuzzo_sabbatucci_timmermann_2020/persistent_component_extensive_params.md)<br>  [ruogu-li/p24_pettenuzzo_sabbatucci_timmermann_2020:persistent_component_params](../../dataframes/ruogu-li--p24_pettenuzzo_sabbatucci_timmermann_2020/persistent_component_params.md)<br>  [ruogu-li/p24_pettenuzzo_sabbatucci_timmermann_2020:regression_results](../../dataframes/ruogu-li--p24_pettenuzzo_sabbatucci_timmermann_2020/regression_results.md)<br>  [ruogu-li/p24_pettenuzzo_sabbatucci_timmermann_2020:suspension_counts_annual](../../dataframes/ruogu-li--p24_pettenuzzo_sabbatucci_timmermann_2020/suspension_counts_annual.md)<br>  [ruogu-li/p24_pettenuzzo_sabbatucci_timmermann_2020:validation_annual_coverage](../../dataframes/ruogu-li--p24_pettenuzzo_sabbatucci_timmermann_2020/validation_annual_coverage.md)<br>  [ruogu-li/p24_pettenuzzo_sabbatucci_timmermann_2020:validation_annual_reconciliation](../../dataframes/ruogu-li--p24_pettenuzzo_sabbatucci_timmermann_2020/validation_annual_reconciliation.md)<br>  [ruogu-li/p24_pettenuzzo_sabbatucci_timmermann_2020:validation_checks](../../dataframes/ruogu-li--p24_pettenuzzo_sabbatucci_timmermann_2020/validation_checks.md)<br>  [ruogu-li/p24_pettenuzzo_sabbatucci_timmermann_2020:validation_quick_resumption](../../dataframes/ruogu-li--p24_pettenuzzo_sabbatucci_timmermann_2020/validation_quick_resumption.md)<br>  |


**Build Commands:**
```
doit
```

