# Dataframe: `ruogu-li/p24_pettenuzzo_sabbatucci_timmermann_2020:omission_events` - Inferred dividend omissions


```{raw} html
<p class="cb-freshness">Data updated <time class="cb-relative-time" datetime="2026-12-09T14:17:26+00:00" title="2026-12-09 14:17 UTC">2026-12-09</time></p>
```


Built from matched_dividend_events, clean_dividend_declarations, clean_dividend_ex_dates and crsp_dsenames by src/calc_omissions.py. One row per missed payment: permno, source_dclrdt (last year's announcement), expected_date, detection_date (expected date plus 100 days), dollars_prior, is_spell_start (first missed payment of a suspension). An expectation counts as met if a regular dividend is declared or goes ex from 45 days before to 100 days after the expected date.


## DataFrame Glimpse

```text
Rows: 11712
Columns: 7
$ permno                  <i64> 10001, 10001, 10001, 10001, 10002
$ source_dclrdt  <datetime[ns]> 2002-06-06 00:00:00, 2002-09-16 00:00:00, 2002-11-27 00:00:00, 2003-02-28 00:00:00, 2008-11-04 00:00:00
$ expected_date  <datetime[ns]> 2003-06-06 00:00:00, 2003-09-16 00:00:00, 2003-11-27 00:00:00, 2004-02-28 00:00:00, 2009-11-04 00:00:00
$ dollars_prior           <f64> 347085.0, 347490.0, 349515.0, 349785.0, 2281110.0
$ comnam                  <str> 'ENERGY WEST INC', 'ENERGY WEST INC', 'ENERGY WEST INC', 'ENERGY WEST INC', 'BANCTRUST FINANCIAL GROUP INC'
$ detection_date <datetime[ns]> 2003-09-14 00:00:00, 2003-12-25 00:00:00, 2004-03-06 00:00:00, 2004-06-07 00:00:00, 2010-02-12 00:00:00
$ is_spell_start         <bool> True, False, False, False, True


```



## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Dataframe `ruogu-li/p24_pettenuzzo_sabbatucci_timmermann_2020:omission_events`, of pipeline `ruogu-li/p24_pettenuzzo_sabbatucci_timmermann_2020`     |
| Where                          | `./_data/omission_events.parquet`                                                                 |
| Content                        | `sha256:97dd3795646fe82e32541cf77179aed22469f42505e638dc31606bfe70a5975f` · 382,423 bytes · 11,712 rows · 7 columns                                                               |
| Built by                       | `doit` in `ruogu-li/p24_pettenuzzo_sabbatucci_timmermann_2020`                                 |
| Series                         | 6 columns documented                                             |





## Dataframe Manifest

| Dataframe Name                 | Inferred dividend omissions                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [omission_events](../ruogu-li--p24_pettenuzzo_sabbatucci_timmermann_2020/omission_events.md)                                       |
| Sources                        | CRSP                                          |
| Tags                           | Derived, Extension, Omissions                                             |
| Data available up to (min)     | 2024-12-29 00:00:00                                                             |
| Data available up to (max)     | 2024-12-29 00:00:00                                                             |
| Dataframe Path                 | `./_data/omission_events.parquet`                                                        |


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

