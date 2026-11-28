p24_pettenuzzo_sabbatucci_timmermann_2020
=========================================

Replication, update and extension of

> Pettenuzzo, Davide, Riccardo Sabbatucci, and Allan Timmermann. "Cash Flow
> News and Stock Price Dynamics." *The Journal of Finance* 75, no. 4 (2020):
> 2221–2270. https://doi.org/10.1111/jofi.12901

FINM 32800 final project (Autumn 2026), project 24.
Group: Gaoyuan Li, Bowen Gong, Chenqi Wang.

## What the paper does

On any day, between zero and more than a hundred firms announce dividends.
The paper compares each announced dividend with the same firm's dividend one
year earlier, adds up across the firms announcing that day, and obtains a
daily "bottom-up" measure of aggregate dividend growth. A state-space model
splits it into a persistent component and noise. The persistent component
predicts future dividend, GDP and consumption growth.

## What this repository does

| Part | Output |
|---|---|
| Replication | Figures 1, 2 and 3; Table II Panel A; Table IV Panel A (1973–2016) |
| Update | The same exhibits through December 2024 |
| Data validation | Identities, a reconciliation against the CRSP index, coverage through time, checkpoints from the paper |
| Extension | Dividend omissions and initiations inferred from CRSP, 1973–2024 |

One command, `doit`, pulls the data, builds every table and figure, compiles
the report (`reports/replication_report.pdf`), builds the ChartBook site
(`docs/`) and runs the tests.

## Results at a glance

On CRSP data (numbers from the last full run; the report prints them from the
pipeline):

- **Replication.** Our 399,069 declarations for 1964–2016 are within 0.8% of
  the paper's 402,115, the Figure 1 checkpoints are reproduced, and every
  observation count matches (169, 40, 171). The persistent component predicts
  dividend growth (t = 3.27 quarterly, 3.26 annual) and nominal GDP and
  consumption growth (t from 2.83 to 5.69), with the paper's signs and
  significance. Coefficient sizes differ, because our filter is simpler, so
  this is a replication of sign and significance, not of magnitude.
- **Did the result hold up after publication?** For dividend growth, yes:
  through 2024, t = 3.81 quarterly and 3.02 annual. For GDP and consumption it
  holds for nominal growth (t from 3.11 to 4.49) and, as before 2016, not for
  real growth (|t| ≤ 0.24). The macro link runs through inflation.
- **Extension.** Omissions inferred from CRSP point the expected way but add
  little: one of the three pre-set criteria is not met, and the one
  out-of-sample gain is small, not significant, and comes from 2020 (see
  Extension below).

## Quick start

You need:

- a WRDS account with access to CRSP,
- [conda](https://github.com/conda-forge/miniforge) (or mamba),
- a LaTeX distribution with `latexmk` on your path
  ([Mac](https://tug.org/mactex/mactex-download.html),
  [Windows](https://tug.org/texlive/windows.html#install)).

```bash
# 1. Create and activate the environment
conda env create -f environment.yml
conda activate p24_pettenuzzo_sabbatucci_timmermann_2020

# 2. Tell the project who you are on WRDS
cp .env.example .env
#    then edit .env and set WRDS_USERNAME

# 3. Tell ChartBook this folder is yours to build (once per clone)
chartbook trust

# 4. Run everything
doit
```

The first WRDS connection asks for your password and offers to save it in
`~/.pgpass`. The CRSP pull takes a few minutes; later runs reuse the files in
`_data/`.

If you prefer pip to conda: `pip install -r requirements.txt` in a Python
3.12 environment.

### Running without WRDS

```bash
USE_SYNTHETIC_DATA=1 doit
```

This runs the whole pipeline on simulated data that has the same tables and
columns as the real pulls. It is how the tests run in GitHub Actions. The
report then says "SYNTHETIC DATA" on its first page: nothing produced this way
is a replication result.

### Useful commands

```bash
doit list              # show all tasks
doit regressions       # run one task (and whatever it depends on)
doit clean             # remove generated files (downloaded data are kept)
pytest                 # run the tests
ruff format . && ruff check --fix .
```

## How the pipeline is organised

```
pull -> tidy -> dividend growth -> persistent component -> regressions
                      |                    |
                      v                    v
                  omissions -> growth incl. omissions -> extension regressions
```

| Step | Script | Writes (in `_data/`) |
|---|---|---|
| Pull | `pull_crsp.py`, `pull_fred.py` | `crsp_dsedist`, `crsp_dsenames`, `crsp_dsedelist`, `crsp_dsi`, `fred_macro` |
| Clean | `clean_dividends.py`, `clean_macro.py` | `clean_dividend_events`, `clean_dividend_declarations`, `clean_macro_quarterly` |
| Growth | `calc_dividend_growth.py` | `matched_dividend_events`, `daily_dividend_growth`, `crsp_topdown_daily` |
| Filter | `calc_persistent_component.py` | `persistent_component` |
| Tables II, IV | `calc_predictive_regressions.py` | `regression_results` |
| Extension | `calc_omissions.py`, `calc_extensive_growth.py`, `calc_extension_regressions.py` | `omission_events`, `initiation_events`, `extensive_margin_index_quarterly`, `persistent_component_extensive`, `extension_*` |
| Validation | `validate_data.py` | `validation_checks` |
| Exhibits | `plot_figures.py`, `make_report_tables.py` | figures and `.tex` tables in `_output/` |

Cleaning scripts only produce tidy data. Analysis lives in the `calc_*`
scripts. Numbers transcribed from the published papers are in
`src/paper_values.py`, which imports nothing from the pipeline.

### Configuration

- `.env` (not committed): `WRDS_USERNAME`, and optionally `DATA_DIR`,
  `OUTPUT_DIR`, `USE_SYNTHETIC_DATA`. See `.env.example`.
- `src/settings.py` (committed): everything that affects results. The sample
  dates `START_DATE` and `END_DATE`, matching windows, filter settings and
  test tolerances are module-level constants. They are never read from `.env`,
  so two people who build the same commit analyse the same sample.

### Design choices you should know about

1. **Prior-year match.** The paper matches each announcement to the same firm's
   announcement "in the same fiscal quarter one year earlier" without stating a
   rule. We take the announcement closest to 365 days earlier, within 45 days.
2. **Two calendars.** Announcements also happen on weekends. Figure 1 uses
   calendar days. The state-space model uses trading days, and an announcement
   on a non-trading day counts on the next trading day.
3. **Simplified filter.** The paper's full model has jumps and stochastic
   volatility, estimated by Gibbs sampling. We estimate the paper's no-jump
   model by maximum likelihood and, for the smooth series, a robust version:
   days with fewer than five matched announcers are treated as missing and
   measurement errors are Student-t. Coefficient magnitudes are therefore not
   expected to match the paper; signs and significance are.
4. **Filtered state in regressions.** Regressions use the filtered state,
   which at each date uses observations up to that date only. Figures show
   the smoothed state. The parameters behind the filtered state are estimated
   on the whole estimation sample, so the replication regressions are in
   sample; only the extension's out-of-sample test freezes everything at the
   end of 2016.
5. **Real or nominal growth in Table IV.** The paper does not say which it
   uses; its consumption source (NIPA Table 2.3.5) is in current dollars,
   while the course description says real GDP. We compute both. Nominal growth
   reproduces all four published columns and real growth shows no
   predictability, so nominal is the replication target
   (`REPLICATION_MACRO_GROWTH` in `src/settings.py`). We made this choice after
   seeing the results, and the report shows both.
6. **Sample end.** The legacy CRSP tables on WRDS end in December 2024, which
   is our update sample end.

## Extension

*Agreed with Jeremy Bejarano at the consultation. This section is what the
extension is graded against.*

**The gap.** The paper's growth rate only uses firms that announce a dividend
both today and one year earlier. A firm that stops paying drops out of the
numerator and the denominator together, so the measure cannot see it.
Pettenuzzo, Sabbatucci and Timmermann (2023, *Journal of Econometrics*) later
added suspensions that they hand-collected from Capital IQ, 8-K filings and
press releases, starting in 2005.

**What we build.** The same idea using CRSP alone, for the whole sample since
1973, rebuilt by `doit`:

1. *Inferred omissions.* A regular dividend from an established payer creates
   an expectation of an announcement one year later. If the firm declares no
   regular dividend from 45 days before to 100 days after the expected date,
   and it is still a listed common stock, we record an omission on the day
   that window closes
   (`_data/omission_events.parquet`). Initiations are inferred by the mirror
   rule.
2. *An omission index.* The quarterly share of expected dividends that were
   omitted, by count and dollar-weighted, dated by when it becomes known
   (`_data/extensive_margin_index_quarterly.parquet`).
3. *Growth including omissions.* Omitting firms enter the daily growth rate
   with zero in the numerator and their prior-year dividend in the
   denominator, and the persistent component is re-extracted
   (`_data/persistent_component_extensive.parquet`). An omission that falls on
   a day the robust filter does not use (fewer than five matched announcers)
   is carried to the next day it does use.
4. *A test.* The paper's regressions for dividend, GDP and consumption growth,
   with the omission index added or with the persistent component replaced,
   in sample (1973–2024) and out of sample (parameters frozen at the end of
   2016, forecasts from 2017).

**Who would use it.** Anyone who uses the paper's daily dividend growth series
and wants to know how much the missing firms matter, and anyone who needs a
long, reproducible history of dividend omissions without hand-collecting
announcements.

**How we will know it worked.** Three criteria, fixed in
`src/calc_extension_regressions.py` and `src/settings.py` before any result
was produced:

1. In the quarterly dividend-growth regression on the full sample, the
   omission share has a negative coefficient with |t| ≥ 1.96.
2. Adding the omission share raises the adjusted R².
3. Out of sample, the specification with the omission share has a lower RMSE
   than the paper's specification.

The report prints the outcome of each. A criterion that fails is reported as
failed.

**What happened on CRSP data.** With the first version of the rule (a
symmetric 45-day window) all three criteria were met (t = −2.67). Data
validation then showed that many of the inferred omissions were firms that had
only moved their board meeting. With the corrected window (45 days early, 100
days late) criterion 1 is not met (t = −1.58); criteria 2 and 3 are met, but
the gains are small (adjusted R² +0.25 points; out-of-sample RMSE ratio
0.992). We did not tune the window to recover significance.

That out-of-sample gain should not be read as evidence. Two checks added after
the results were in: a Clark–West test of the dividend forecast against the
baseline gives t = 1.03 (one-sided p = 0.15), and without the four forecasts
made in 2020 the ratio is 1.007, slightly worse than the baseline. Both are in
`_data/extension_oos_robustness.parquet` and the report. Our reading:
omissions point the expected way but add little beyond the persistent
component, which supports the authors' remark that suspensions have not
mattered much historically, now with data back to 1973.

**Data validation for the extension.** Inferred suspending firms per year are
compared with the hand-collected counts of the 2023 paper. The tolerance set in
advance was 50%. On CRSP data 2020 passes (178 inferred, 198 hand-collected),
but 2008 and 2009 do not (155 vs 78, 176 vs 76). We checked six small banks our
rule flags in 2009 against their filings
(`data_manual/suspension_hand_check.csv`): all six stopped paying, and only one
announced it in a stand-alone release. An announcement-based list misses such
quiet suspensions, so after seeing these results we changed the 2008 and 2009
checks to a recorded expected outcome (our count is at least theirs); 2020
keeps the 50% tolerance. The inference rule is also unit-tested on simulated
data where the true suspensions are known.

**Known limits.** CRSP only records dividends that were paid, so an omission is
detected 100 days after the dividend was due. A firm that moves its
declaration date by more than that is flagged by mistake. The window was
widened on the late side (from 45 to 100 days) after the first run on CRSP
data, when the largest inferred suspenders of 2008 and 2009 turned out to
include firms such as Exelon and Norfolk Southern that had only moved their
board meetings.

Because that late window is longer than a quarter, one declaration can meet
two expectations: a quarterly payer that skips a single quarter, or cuts to
semi-annual payments, produces no omission. The measure catches suspensions,
not every missed payment (pinned by a test in `test_omissions.py`).

An unmet expectation is dropped when the firm has left the listed common
stocks by the time the window closes. That is right for mergers, but it also
drops firms delisted for performance after missing a payment. On CRSP data
there are 253 such cases since 1973; keeping them adds at most 8 suspending
firms in any year and leaves the dollar omission share 0.9999 correlated with
our version, so we keep the simpler rule.

## Tests

```bash
pytest
```

| File | What it checks | Needs WRDS data |
|---|---|---|
| `test_clean_dividends.py` | each cleaning filter | no |
| `test_dividend_growth.py` | matching rule, aggregation, the paper's worked examples | no |
| `test_persistent_component.py` | the filter recovers known parameters, resists outliers, never uses the future, freezes parameters after 2016 | no |
| `test_predictive_regressions.py` | timing of the regressions: next-period left-hand side, lags, period-end regressors | no |
| `test_omissions.py` | the omission and initiation rules on hand-built cases | no |
| `test_extensive_growth.py` | growth that includes omitted dividends | no |
| `test_extension_regressions.py` | the success scorecard, the out-of-sample split, the Clark–West test and the 2020 robustness ratio | no |
| `test_synthetic_recovery.py` | the pipeline recovers suspensions and the growth component planted in simulated data | no |
| `test_validation.py` | every data validation check passed | partly |
| `test_replication_vs_paper.py` | observation counts, signs and significance against the paper | yes |

GitHub Actions runs `pytest` on every push and pull request
(`.github/workflows/python_tests.yml`). It has no WRDS account, so tests that
need CRSP data skip themselves there and run locally as part of `doit`.

Tolerances are constants in `src/settings.py`. They were fixed before
results existed, except for three choices we made after seeing results and
state wherever they are used: nominal growth as the Table IV target, the
Figure 3 range in `TOL_FIGURE3_RANGE` (−0.05 to 0.20; the paper describes
roughly 0 to 0.15 and our maximum is 0.160), and the one-sided 2008 and 2009
suspension checks. If a replication test fails on real data, find out why and
document it; do not loosen the tolerance.

## Publishing the site

`doit` builds the ChartBook site into `docs/` (ignored by git). To publish it
on GitHub Pages:

```bash
ghp-import -n -p -f docs
```

This pushes the contents of `docs/` to a `gh-pages` branch. Then, on GitHub:
Settings → Pages → Source: "Deploy from a branch" → `gh-pages` / `(root)`.
The site is built locally, not in GitHub Actions, because the build needs
CRSP data.

## Data and licensing

CRSP data are licensed and must never be committed. `_data/` and `_output/`
are in `.gitignore`, as is `.env`. Do not add data files with `git add -f`.

## Project template

Scaffolded with [cruft](https://cruft.github.io/cruft/) from
[cookiecutter_chartbook](https://github.com/backofficedev/cookiecutter_chartbook).
`cruft check` tells you whether the template has moved on; `cruft update`
pulls in its changes.
