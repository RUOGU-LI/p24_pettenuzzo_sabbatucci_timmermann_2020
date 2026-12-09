# Dataframe: `ruogu-li/p24_pettenuzzo_sabbatucci_timmermann_2020:crsp_dsi` - CRSP daily index file (raw)


```{raw} html
<p class="cb-freshness">Data updated <time class="cb-relative-time" datetime="2026-12-09T14:15:27+00:00" title="2026-12-09 14:15 UTC">2026-12-09</time></p>
```


crsp.dsi: date, vwretd, vwretx, totval, usdval. The difference vwretd - vwretx gives the top-down dividend yield; the dates also define the trading-day calendar.


## DataFrame Glimpse

```text
Rows: 15355
Columns: 5
$ date   <datetime[ns]> 1964-01-02 00:00:00, 1964-01-03 00:00:00, 1964-01-06 00:00:00, 1964-01-07 00:00:00, 1964-01-08 00:00:00
$ vwretd          <f64> 0.006113, 0.001933, 0.002638, 0.000586, 0.00343
$ vwretx          <f64> 0.006085, 0.001889, 0.002613, 0.000475, 0.003413
$ totval          <f64> 429407939.0, 430260322.0, 431552401.0, 431761666.0, 433218548.0
$ usdval          <f64> 424351396.0, 429353184.0, 430246826.0, 431521997.0, 431719329.0


```



## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Dataframe `ruogu-li/p24_pettenuzzo_sabbatucci_timmermann_2020:crsp_dsi`, of pipeline `ruogu-li/p24_pettenuzzo_sabbatucci_timmermann_2020`     |
| Where                          | `./_data/crsp_dsi.parquet`                                                                 |
| Content                        | `sha256:3871831fd9ca0d5e6761aa6b25df8f67eb59f787b41b37f0713e2ffb8149dd6a` · 635,565 bytes · 15,355 rows · 5 columns                                                               |
| Built by                       | `doit` in `ruogu-li/p24_pettenuzzo_sabbatucci_timmermann_2020`                                 |
| Series                         | 4 columns documented                                             |





## Dataframe Manifest

| Dataframe Name                 | CRSP daily index file (raw)                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [crsp_dsi](../ruogu-li--p24_pettenuzzo_sabbatucci_timmermann_2020/crsp_dsi.md)                                       |
| Sources                        | CRSP                                          |
| Providers                      | WRDS                                        |
| Tags                           | Raw, Crsp, Index                                             |
| Access Types                   | Subscription                                      |
| How is data pulled?            | SQL via the wrds Python package (src/pull_crsp.py)                                                   |
| Data available up to (min)     | 2024-12-31 00:00:00                                                             |
| Data available up to (max)     | 2024-12-31 00:00:00                                                             |
| Dataframe Path                 | `./_data/crsp_dsi.parquet`                                                        |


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

