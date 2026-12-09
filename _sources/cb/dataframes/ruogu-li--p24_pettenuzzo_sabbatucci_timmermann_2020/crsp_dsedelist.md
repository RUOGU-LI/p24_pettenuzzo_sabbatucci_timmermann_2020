# Dataframe: `ruogu-li/p24_pettenuzzo_sabbatucci_timmermann_2020:crsp_dsedelist` - CRSP delisting events (raw)


```{raw} html
<p class="cb-freshness">Data updated <time class="cb-relative-time" datetime="2026-12-09T14:15:26+00:00" title="2026-12-09 14:15 UTC">2026-12-09</time></p>
```


crsp.dsedelist: permno, dlstdt, dlstcd. Kept for reference when inspecting inferred omissions close to a delisting.


## DataFrame Glimpse

```text
Rows: 38872
Columns: 3
$ permno          <i64> 10000, 10001, 10002, 10003, 10004
$ dlstdt <datetime[ns]> 1987-06-11 00:00:00, 2017-08-03 00:00:00, 2013-02-15 00:00:00, 1995-12-15 00:00:00, 1986-01-17 00:00:00
$ dlstcd          <i64> 560, 233, 231, 231, 575


```



## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Dataframe `ruogu-li/p24_pettenuzzo_sabbatucci_timmermann_2020:crsp_dsedelist`, of pipeline `ruogu-li/p24_pettenuzzo_sabbatucci_timmermann_2020`     |
| Where                          | `./_data/crsp_dsedelist.parquet`                                                                 |
| Content                        | `sha256:3b841f340e5ef17fb5342462c77f69992a349b95065c6ecd1dc7c0320d341da6` · 418,842 bytes · 38,872 rows · 3 columns                                                               |
| Built by                       | `doit` in `ruogu-li/p24_pettenuzzo_sabbatucci_timmermann_2020`                                 |
| Series                         | 2 columns documented                                             |





## Dataframe Manifest

| Dataframe Name                 | CRSP delisting events (raw)                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [crsp_dsedelist](../ruogu-li--p24_pettenuzzo_sabbatucci_timmermann_2020/crsp_dsedelist.md)                                       |
| Sources                        | CRSP                                          |
| Providers                      | WRDS                                        |
| Tags                           | Raw, Crsp                                             |
| Access Types                   | Subscription                                      |
| How is data pulled?            | SQL via the wrds Python package (src/pull_crsp.py)                                                   |
| Data available up to (min)     | 2024-12-31 00:00:00                                                             |
| Data available up to (max)     | 2024-12-31 00:00:00                                                             |
| Dataframe Path                 | `./_data/crsp_dsedelist.parquet`                                                        |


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

