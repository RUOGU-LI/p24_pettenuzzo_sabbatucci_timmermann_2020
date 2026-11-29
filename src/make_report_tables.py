"""Write every LaTeX table and every number quoted in the report.

Nothing in the report is typed by hand. Tables are written to OUTPUT_DIR as
.tex fragments, and single numbers are written to report_numbers.tex as LaTeX
macros (for example \\NDividendEvents), which the report \\input's.

Replication tables put our estimate next to the published value so the
reader can compare them without opening the paper.
"""

from pathlib import Path

import numpy as np
import pandas as pd

import calc_dividend_growth
import calc_extension_regressions
import calc_extensive_growth
import calc_omissions
import calc_persistent_component
import calc_predictive_regressions
import clean_dividends
import paper_values
import pull_crsp
import validate_data
from settings import (
    END_DATE,
    MATCH_WINDOW_DAYS,
    MIN_ANNOUNCERS_ROBUST,
    NEWEY_WEST_LAGS,
    OMISSION_GRACE_DAYS,
    OMISSION_LATE_DAYS,
    OOS_START_DATE,
    PAPER_END_DATE,
    REPLICATION_MACRO_GROWTH,
    SIGNIFICANCE_T,
    START_DATE,
    STUDENT_T_DOF,
    TOL_FIGURE3_RANGE,
    TOL_QUICK_RESUMPTION_MAX,
    TOL_SUSPENSION_COUNT_REL,
    config,
)

DATA_DIR = Path(config("DATA_DIR"))
OUTPUT_DIR = Path(config("OUTPUT_DIR"))


def stars(tstat):
    """Significance stars from a t-statistic (10%, 5%, 1%, two-sided)."""
    t = abs(tstat)
    return "***" if t >= 2.576 else "**" if t >= 1.96 else "*" if t >= 1.645 else ""


def coef_cell(coef, tstat, digits=2):
    """Format 'coefficient with stars (t-statistic)'."""
    if pd.isna(coef):
        return ""
    return f"{coef:.{digits}f}{stars(tstat)} ({tstat:.2f})"


def write_table(df, name, column_format=None, index=False):
    """Write a DataFrame as a booktabs LaTeX tabular to OUTPUT_DIR."""
    text = df.to_latex(index=index, escape=True, na_rep="", column_format=column_format)
    (OUTPUT_DIR / f"{name}.tex").write_text(text)


def _lookup(results, variable, **conditions):
    """Return the result row for one variable of one regression, or None."""
    mask = results["variable"] == variable
    for key, value in conditions.items():
        mask &= results[key] == value
    hit = results[mask]
    return hit.iloc[0] if len(hit) else None


def table_filter_counts(counts):
    """Rows remaining after each cleaning step."""
    df = counts.rename(columns={"step": "Step", "rows": "Rows"})
    df["Rows"] = df["Rows"].map("{:,}".format)
    write_table(df, "table_filter_counts", column_format="lr")


def table_state_space_params(params):
    """Our parameter estimates next to Table I of the paper."""
    wide = params.pivot_table(
        index="parameter", columns=["model", "sample"], values="value"
    )
    published = paper_values.TABLE1_1973_2016
    labels = {
        "mu_bar": ("Mean of persistent component", published["mu_d"]),
        "phi": ("Persistence", published["phi_mu"]),
        "sigma_mu": ("Volatility of persistent shocks", published["sigma_mu"]),
        "sigma_d": ("Temporary shocks (sd; t scale for robust)", np.nan),
    }
    rows = []
    for key, (label, paper_value) in labels.items():
        rows.append(
            {
                "Parameter": label,
                "No jumps": f"{wide.loc[key, ('nojump', 'paper')]:.4f}",
                "Robust": f"{wide.loc[key, ('robust', 'paper')]:.4f}",
                "Robust, updated": f"{wide.loc[key, ('robust', 'update')]:.4f}",
                "Paper (full model)": ""
                if pd.isna(paper_value)
                else f"{paper_value:.3f}",
            }
        )
    write_table(pd.DataFrame(rows), "table_state_space_params", column_format="lrrrr")


def table2_panel_a(results):
    """Dividend growth predictability: ours, the paper, and the update."""
    rows = []
    for spec, label in [("quarterly", "Quarterly"), ("annual", "Annual")]:
        published = paper_values.TABLE2_PANEL_A[(spec, "1973-2016")]
        ours = _lookup(results, "mu", table="table2a", sample="paper", spec=spec)
        ours_dp = _lookup(results, "log_dp", table="table2a", sample="paper", spec=spec)
        upd = _lookup(results, "mu", table="table2a", sample="update", spec=spec)
        upd_dp = _lookup(results, "log_dp", table="table2a", sample="update", spec=spec)
        rows += [
            {
                "Horizon": label,
                "": "Persistent component",
                "Replication": coef_cell(ours["coef"], ours["tstat"]),
                "Paper": coef_cell(published["beta_mu"], published["t_mu"]),
                "Update": coef_cell(upd["coef"], upd["tstat"]),
            },
            {
                "Horizon": "",
                "": "Dividend-price ratio",
                "Replication": coef_cell(ours_dp["coef"], ours_dp["tstat"]),
                "Paper": f"{published['beta_dp']:.2f}",
                "Update": coef_cell(upd_dp["coef"], upd_dp["tstat"]),
            },
            {
                "Horizon": "",
                "": "R-squared",
                "Replication": f"{ours['r2']:.2%}",
                "Paper": f"{published['r2']:.2%}",
                "Update": f"{upd['r2']:.2%}",
            },
            {
                "Horizon": "",
                "": "Observations",
                "Replication": f"{ours['nobs']}",
                "Paper": f"{published['n_obs']}",
                "Update": f"{upd['nobs']}",
            },
        ]
    write_table(pd.DataFrame(rows), "table2_panel_a", column_format="llrrr")


def table4_panel_a(results):
    """GDP and consumption growth predictability, real and nominal.

    The paper reports one set of numbers and does not say whether growth is
    real or nominal, so both of our versions are shown next to it. The memo
    rows regress GDP-deflator inflation on the persistent component; the
    paper has no such column.
    """
    rows = []
    labels = {
        "gdp_nominal": ("GDP, nominal", "gdp"),
        "consumption_nominal": ("Consumption, nominal", "consumption"),
        "gdp": ("GDP, real", "gdp"),
        "consumption": ("Consumption, real", "consumption"),
        "inflation": ("Memo: inflation (GDP deflator)", None),
    }
    for series, (label, paper_key) in labels.items():
        for lag_key, lag_label in [("no_lag", "no lag"), ("with_lag", "with lag")]:
            spec = f"{series}_{lag_key}"
            published = (
                paper_values.TABLE4_PANEL_A[(paper_key, lag_key)] if paper_key else None
            )
            ours = _lookup(results, "mu", table="table4a", sample="paper", spec=spec)
            upd = _lookup(results, "mu", table="table4a", sample="update", spec=spec)
            rows.append(
                {
                    "Dependent variable": f"{label}, {lag_label}",
                    "Replication": coef_cell(ours["coef"], ours["tstat"]),
                    "Paper": ""
                    if published is None
                    else coef_cell(published["beta_mu"], published["t_mu"]),
                    "Update": coef_cell(upd["coef"], upd["tstat"]),
                    "R2, replication": f"{ours['r2']:.2%}",
                    "R2, paper": "" if published is None else f"{published['r2']:.2%}",
                    "N": f"{ours['nobs']}",
                }
            )
    write_table(pd.DataFrame(rows), "table4_panel_a", column_format="lrrrrrr")


def format_check_value(value, check):
    """Readable value for the validation table.

    Dollar amounts in millions or billions, counts with thousands separators,
    shares and ratios with three decimals.
    """
    if pd.isna(value):
        return ""
    if "dollars" in check and abs(value) >= 1e6:
        return f"${value / 1e9:.2f}bn" if abs(value) >= 1e9 else f"${value / 1e6:.1f}m"
    if float(value).is_integer():
        return f"{value:,.0f}"
    return f"{value:.3f}"


def table_validation(checks):
    """Every validation check with its tolerance and outcome."""
    df = checks.copy()

    def outcome(row):
        if not row["applicable"]:
            return "n/a (synthetic data)"
        return "pass" if row["passed"] else "FAIL"

    out = pd.DataFrame(
        {
            "Kind": df["kind"],
            "Check": df["check"],
            "Value": [
                format_check_value(v, c) for v, c in zip(df["value"], df["check"])
            ],
            "Benchmark": [
                format_check_value(v, c) for v, c in zip(df["benchmark"], df["check"])
            ],
            "Tolerance": df["tolerance"],
            "Result": df.apply(outcome, axis=1),
        }
    )
    write_table(out, "table_validation", column_format="lp{5.2cm}rrll")


def table_extension_regressions(results, sample="update"):
    """Do omissions add predictive power? In-sample results."""
    spec_labels = {
        "baseline": "Baseline",
        "plus_omissions": "+ omissions",
        "plus_omissions_initiations": "+ omissions, initiations",
        "mu_ext": "Persistent comp. incl. omissions",
    }
    depvar_labels = {
        "dividend": "Dividend growth",
        "gdp": f"GDP growth ({REPLICATION_MACRO_GROWTH})",
        "consumption": f"Consumption growth ({REPLICATION_MACRO_GROWTH})",
    }
    rows = []
    for depvar, depvar_label in depvar_labels.items():
        for spec, spec_label in spec_labels.items():
            cond = {"sample": sample, "depvar": depvar, "spec": spec}
            mu = _lookup(results, "mu", **cond)
            om = _lookup(results, "omission_share", **cond)
            ini = _lookup(results, "initiation_share", **cond)
            rows.append(
                {
                    "Dependent variable": depvar_label,
                    "Specification": spec_label,
                    "Persistent comp.": coef_cell(mu["coef"], mu["tstat"]),
                    "Omission share": ""
                    if om is None
                    else coef_cell(om["coef"], om["tstat"]),
                    "Initiation share": ""
                    if ini is None
                    else coef_cell(ini["coef"], ini["tstat"]),
                    "Adj. R2": f"{mu['adj_r2']:.2%}",
                    "N": f"{mu['nobs']}",
                }
            )
            depvar_label = ""
    write_table(
        pd.DataFrame(rows), "table_extension_regressions", column_format="llrrrrr"
    )


def table_extension_oos(oos):
    """Out-of-sample RMSE relative to the baseline."""
    wide = oos.pivot(index="spec", columns="depvar", values="rmse_ratio_to_baseline")
    order = ["baseline", "plus_omissions", "plus_omissions_initiations", "mu_ext"]
    labels = [
        "Baseline",
        "+ omissions",
        "+ omissions, initiations",
        "Persistent comp. incl. omissions",
    ]
    out = pd.DataFrame(
        {
            "Specification": labels,
            "Dividend growth": [f"{wide.loc[s, 'dividend']:.3f}" for s in order],
            f"GDP growth ({REPLICATION_MACRO_GROWTH})": [
                f"{wide.loc[s, 'gdp']:.3f}" for s in order
            ],
            f"Consumption growth ({REPLICATION_MACRO_GROWTH})": [
                f"{wide.loc[s, 'consumption']:.3f}" for s in order
            ],
        }
    )
    write_table(out, "table_extension_oos", column_format="lrrr")


def table_extension_oos_robustness(robustness):
    """Clark-West tests and RMSE ratios without the excluded forecast years."""
    specs = {
        "plus_omissions": "+ omissions",
        "plus_omissions_initiations": "+ omissions, initiations",
        "mu_ext": "Persistent comp. incl. omissions",
    }
    depvars = {
        "dividend": "Dividend",
        "gdp": f"GDP ({REPLICATION_MACRO_GROWTH})",
        "consumption": f"Consumption ({REPLICATION_MACRO_GROWTH})",
    }
    excluded = ", ".join(
        str(y) for y in calc_extension_regressions.ROBUSTNESS_EXCLUDED_YEARS
    )
    rows = []
    for depvar, dep_label in depvars.items():
        for spec, spec_label in specs.items():
            r = robustness[
                (robustness["depvar"] == depvar) & (robustness["spec"] == spec)
            ]
            r = r.iloc[0]
            rows.append(
                {
                    "Growth": dep_label,
                    "Specification": spec_label,
                    "Clark-West t": "n/a"
                    if pd.isna(r["clark_west_t"])
                    else f"{r['clark_west_t']:.2f}",
                    "One-sided p": "n/a"
                    if pd.isna(r["clark_west_p"])
                    else f"{r['clark_west_p']:.2f}",
                    f"RMSE ratio without {excluded}": f"{r['rmse_ratio_excluding']:.3f}",
                }
            )
    write_table(
        pd.DataFrame(rows), "table_extension_oos_robustness", column_format="llrrr"
    )


def table_extension_scorecard(scorecard):
    """The three pre-registered success criteria and their outcomes."""
    out = pd.DataFrame(
        {
            "Criterion": scorecard["criterion"],
            "Value": scorecard["value"].map("{:.3f}".format),
            "Threshold": scorecard["threshold"].map("{:.2f}".format),
            "Result": scorecard["passed"].map({True: "met", False: "not met"}),
        }
    )
    write_table(out, "table_extension_scorecard", column_format="p{7cm}rrl")


def table_suspension_counts(annual, first_year=2005):
    """Inferred suspensions per year next to hand-collected counts."""
    published = paper_values.PST2023_SUSPENDERS
    hand = {
        2008: published["2008"],
        2009: published["2009"],
        2020: published["2020_jan_to_sep"],
    }
    df = annual[annual["year"] >= first_year].copy()
    out = pd.DataFrame(
        {
            "Year": df["year"].astype(str),
            "Missed payments": df["n_missed_payments"].map("{:,}".format),
            "Suspending firms": df["n_suspending_firms"].map("{:,}".format),
            "Hand-collected": df["year"].map(
                lambda y: f"{hand[y]}" if y in hand else ""
            ),
        }
    )
    write_table(out, "table_suspension_counts", column_format="lrrr")


def table_suspension_hand_check(hand_check):
    """Inferred suspensions checked by hand against company filings."""
    out = pd.DataFrame(
        {
            "Company": hand_check["company"],
            "Due (inferred)": hand_check["inferred_expected_date"],
            "Stopped paying": hand_check["confirmed"],
            "How it was disclosed": hand_check["how_announced"],
        }
    )
    write_table(out, "table_suspension_hand_check", column_format="lllp{5.5cm}")


def write_report_numbers(
    events,
    matched,
    daily,
    omissions,
    initiations,
    oos,
    source,
    replication,
    hand_check,
    findings=None,
):
    """Write single numbers used in the text as LaTeX macros."""

    def mu_coef(spec):
        row = _lookup(replication, "mu", table="table4a", sample="paper", spec=spec)
        return f"{row['coef']:.3f}"

    in_sample = daily[(daily["date"] >= START_DATE) & (daily["date"] <= END_DATE)]
    dividend_oos = oos[
        (oos["depvar"] == "dividend") & (oos["spec"] == "plus_omissions")
    ]
    numbers = {
        "DataSource": "WRDS (CRSP) and FRED"
        if source == "wrds"
        else "SYNTHETIC DATA (not a replication result)",
        "SampleStartYear": f"{START_DATE.year}",
        "PaperEndYear": f"{PAPER_END_DATE.year}",
        "UpdateEndYear": f"{END_DATE.year}",
        "OosStartYear": f"{OOS_START_DATE.year}",
        "NDividendEvents": f"{len(events):,}",
        "ShareMatched": f"{100 * matched['matched'].mean():.1f}",
        "ShareDaysWithGrowth": f"{100 * in_sample['log_growth'].notna().mean():.1f}",
        "MedianAnnouncers": f"{in_sample['n_announcers'].median():.0f}",
        "MatchWindowDays": f"{MATCH_WINDOW_DAYS}",
        "MinAnnouncersRobust": f"{MIN_ANNOUNCERS_ROBUST}",
        "StudentTDof": f"{STUDENT_T_DOF:.0f}",
        "NeweyWestLags": f"{NEWEY_WEST_LAGS}",
        "OmissionGraceDays": f"{OMISSION_GRACE_DAYS}",
        "OmissionLateDays": f"{OMISSION_LATE_DAYS}",
        "BetaGdpNominal": mu_coef("gdp_nominal_no_lag"),
        "BetaGdpReal": mu_coef("gdp_no_lag"),
        "BetaInflation": mu_coef("inflation_no_lag"),
        "NHandChecked": f"{len(hand_check)}",
        "NHandConfirmed": f"{int((hand_check['confirmed'] == 'yes').sum())}",
        "NHandStandAlone": f"{int((hand_check['how_announced'] == 'stand-alone press release').sum())}",
        "NOmissions": f"{len(omissions):,}",
        "NSuspendingFirms": f"{int(omissions['is_spell_start'].sum()):,}",
        "NInitiations": f"{len(initiations):,}",
        "OosNForecasts": f"{int(dividend_oos['n_forecasts'].iloc[0])}",
        "OosRmseRatioDividend": f"{dividend_oos['rmse_ratio_to_baseline'].iloc[0]:.3f}",
    }
    numbers.update(findings or {})
    lines = [f"\\newcommand{{\\{key}}}{{{value}}}" for key, value in numbers.items()]
    (OUTPUT_DIR / "report_numbers.tex").write_text("\n".join(lines) + "\n")


def _check(checks, text):
    """The validation row whose check name contains text."""
    row = checks[checks["check"].str.contains(text, regex=False)]
    if len(row) != 1:
        raise ValueError(f"expected one validation check matching {text!r}")
    return row.iloc[0]


def describe_t(tstat, threshold=SIGNIFICANCE_T):
    """'positive and significant', 'negative and significant' or 'not significant'."""
    if abs(tstat) < threshold:
        return "not significant"
    return ("positive" if tstat > 0 else "negative") + " and significant"


def _years(years):
    """Format a set of years as 2008--2009 or 2009."""
    years = sorted(years)
    if not years:
        return "none"
    if years == list(range(years[0], years[-1] + 1)) and len(years) > 1:
        return f"{years[0]}--{years[-1]}"
    return ", ".join(str(y) for y in years)


def finding_numbers(
    filter_counts,
    checks,
    coverage,
    params,
    states,
    states_ext,
    replication,
    extension,
    scorecard,
    oos,
    robustness,
    quarterly,
    annual,
):
    """Numbers quoted in captions and in the text about what was found."""
    out = {}

    # Sample construction
    rows = filter_counts["rows"].to_numpy()
    drops = rows[:-1] - rows[1:]
    k = int(np.argmax(drops))
    out["FilterLargestStep"] = str(filter_counts["step"].iloc[k + 1])
    out["FilterLargestDrop"] = f"{int(drops[k]):,}"
    out["FilterLargestShare"] = f"{100 * drops[k] / rows[k]:.0f}"
    declared = _check(checks, "Declared dividends")
    out["NDeclaredPaperSample"] = f"{int(declared['value']):,}"
    out["PaperDeclared"] = f"{int(declared['benchmark']):,}"
    out["DeclaredGapPct"] = (
        f"{100 * abs(declared['value'] / declared['benchmark'] - 1):.1f}"
    )

    # Figure 1 checkpoints and the reconciliation with the CRSP index
    apr_n = _check(checks, "2014-04-24: n_announcers")
    apr_d = _check(checks, "2014-04-24: dollars")
    jun_g = _check(checks, "2014-06-22: gross_growth")
    out["FigOneAprAnnouncers"] = f"{int(apr_n['value'])}"
    out["PaperFigOneAprAnnouncers"] = f"{int(apr_n['benchmark'])}"
    out["FigOneAprDollarsBn"] = f"{apr_d['value'] / 1e9:.2f}"
    out["PaperFigOneAprDollarsBn"] = f"{apr_d['benchmark'] / 1e9:.2f}"
    out["FigOneJunGrowth"] = f"{jun_g['value']:.3f}"
    out["PaperFigOneJunGrowth"] = f"{jun_g['benchmark']:.2f}"
    out["TopdownRatio"] = f"{_check(checks, 'Median annual ratio')['value']:.2f}"
    out["TopdownCorr"] = (
        f"{_check(checks, 'Correlation of annual growth')['value']:.2f}"
    )
    out["MinCoverage"] = f"{100 * _check(checks, 'Lowest yearly share')['value']:.1f}"
    cov = coverage[coverage["year"] >= START_DATE.year]
    low = cov.loc[cov["median_announcers"].idxmin()]
    out["MinMedianAnnouncers"] = f"{low['median_announcers']:.0f}"
    out["MinMedianAnnouncersYear"] = f"{int(low['year'])}"
    applicable = checks[checks["applicable"]]
    out["NChecks"] = f"{len(applicable)}"
    out["NChecksPassed"] = f"{int(applicable['passed'].sum())}"

    # State-space parameters and Figure 3
    est = params[(params["model"] == "robust") & (params["sample"] == "paper")]
    est = est.set_index("parameter")["value"]
    paper = paper_values.TABLE1_1973_2016
    out["PhiRobust"] = f"{est['phi']:.4f}"
    out["MuBarRobust"] = f"{est['mu_bar']:.3f}"
    out["SigmaMuRobust"] = f"{est['sigma_mu']:.4f}"
    out["PaperPhi"] = f"{paper['phi_mu']:.3f}"
    out["PaperMuBar"] = f"{paper['mu_d']:.3f}"
    out["PaperSigmaMu"] = f"{paper['sigma_mu']:.3f}"
    in_paper = (states["date"] >= START_DATE) & (states["date"] <= PAPER_END_DATE)

    def smoothed(model, sample, frame=states, mask=in_paper):
        sub = frame[mask]
        return calc_persistent_component.select_state(
            sub, model, sample, "smoothed"
        ).dropna()

    robust = smoothed("robust", "paper")
    nojump = smoothed("nojump", "paper")
    out["FigThreeMin"] = f"{robust.min():.3f}"
    out["FigThreeMax"] = f"{robust.max():.3f}"
    out["FigThreeNegYears"] = _years(set(robust[robust < 0].index.year))
    out["PaperFigThreeNegYears"] = _years(paper_values.FIGURE3_NEGATIVE_YEARS)
    out["PaperFigThreeLow"] = f"{paper_values.FIGURE3_APPROX_RANGE[0]:.0f}"
    out["PaperFigThreeHigh"] = f"{paper_values.FIGURE3_APPROX_RANGE[1]:.2f}"
    out["TolFigThreeLow"] = f"{TOL_FIGURE3_RANGE[0]:.2f}"
    out["TolFigThreeHigh"] = f"{TOL_FIGURE3_RANGE[1]:.2f}"
    out["NoJumpRoughness"] = (
        f"{nojump.diff().abs().mean() / robust.diff().abs().mean():.1f}"
    )

    # Tables II and IV, paper sample and update
    def mu_row(table, sample, spec):
        return _lookup(replication, "mu", table=table, sample=sample, spec=spec)

    for name, spec in (("Q", "quarterly"), ("A", "annual")):
        for suffix, sample in (("", "paper"), ("Upd", "update")):
            row = mu_row("table2a", sample, spec)
            out[f"Two{name}Coef{suffix}"] = f"{row['coef']:.3f}"
            out[f"Two{name}T{suffix}"] = f"{row['tstat']:.2f}"
    out["PaperTwoQCoef"] = (
        f"{paper_values.TABLE2_PANEL_A[('quarterly', '1973-2016')]['beta_mu']:.2f}"
    )
    out["PaperTwoACoef"] = (
        f"{paper_values.TABLE2_PANEL_A[('annual', '1973-2016')]['beta_mu']:.2f}"
    )
    nominal = [
        f"{s}_nominal_{lag}"
        for s in ("gdp", "consumption")
        for lag in ("no_lag", "with_lag")
    ]
    real = [
        f"{s}_{lag}" for s in ("gdp", "consumption") for lag in ("no_lag", "with_lag")
    ]
    for suffix, sample in (("", "paper"), ("Upd", "update")):
        t_nom = [mu_row("table4a", sample, s)["tstat"] for s in nominal]
        t_real = [abs(mu_row("table4a", sample, s)["tstat"]) for s in real]
        out[f"FourNominalMinT{suffix}"] = f"{min(t_nom):.2f}"
        out[f"FourNominalMaxT{suffix}"] = f"{max(t_nom):.2f}"
        out[f"FourRealMaxT{suffix}"] = f"{max(t_real):.2f}"

    # The update figure: lows of the persistent component
    upd = calc_persistent_component.select_state(
        states, "robust", "update", "smoothed"
    ).dropna()
    out["MuLowCovid"] = f"{upd[upd.index.year == 2020].min():.3f}"
    out["MuLowCrisis"] = f"{upd[upd.index.year.isin([2008, 2009])].min():.3f}"

    # Extension: omission index, suspension counts, mu with omissions
    q = quarterly[quarterly["date"] >= START_DATE].set_index("date")
    share = q[calc_extension_regressions.OMISSION_INDEX_COLUMN]
    peak = share.idxmax()
    out["OmissionPeakShare"] = f"{100 * share.max():.1f}"
    out["OmissionPeakQuarter"] = f"{peak.year}Q{peak.quarter}"
    out["OmissionMeanShare"] = f"{100 * share.mean():.1f}"
    covid = share[share.index.year == 2020]
    out["OmissionCovidShare"] = f"{100 * covid.max():.1f}"
    counts = annual.set_index("year")["n_suspending_firms"]
    hand = paper_values.PST2023_SUSPENDERS
    for name, year, key in (
        ("Eight", 2008, "2008"),
        ("Nine", 2009, "2009"),
        ("Twenty", 2020, "2020_jan_to_sep"),
    ):
        out[f"SuspOurs{name}"] = f"{int(counts.get(year, 0))}"
        out[f"SuspHand{name}"] = f"{hand[key]}"
    out["SuspensionTolPct"] = f"{100 * TOL_SUSPENSION_COUNT_REL:.0f}"
    out["SuspRatioCrisis"] = (
        f"{(counts.get(2008, 0) + counts.get(2009, 0)) / (hand['2008'] + hand['2009']):.1f}"
    )
    mu = calc_persistent_component.select_state(states, "robust", "update", "filtered")
    mu_ext = calc_extension_regressions.extensive_state(states_ext, "update")
    both = pd.concat([mu, mu_ext], axis=1, keys=["mu", "mu_ext"]).dropna()
    nine = both[both.index.year == 2009].mean()
    out["MuExtCorr"] = f"{both['mu'].corr(both['mu_ext']):.3f}"
    out["MuExtGapPp"] = f"{100 * abs((both['mu_ext'] - both['mu']).mean()):.1f}"
    out["MuNineMean"] = f"{nine['mu']:.3f}"
    out["MuExtNineMean"] = f"{nine['mu_ext']:.3f}"

    # Extension regressions, scorecard and out-of-sample robustness
    def ext_row(depvar, spec, variable):
        return _lookup(extension, variable, sample="update", depvar=depvar, spec=spec)

    for name, depvar in (
        ("Dividend", "dividend"),
        ("Gdp", "gdp"),
        ("Consumption", "consumption"),
    ):
        row = ext_row(depvar, "plus_omissions", "omission_share")
        out[f"OmissionCoef{name}"] = f"{row['coef']:.3f}"
        out[f"OmissionT{name}"] = f"{row['tstat']:.2f}"
        out[f"OmissionDesc{name}"] = describe_t(row["tstat"])
    base = ext_row("dividend", "baseline", "mu")
    plus = ext_row("dividend", "plus_omissions", "mu")
    out["AdjRsqGainPp"] = f"{100 * (plus['adj_r2'] - base['adj_r2']):.2f}"
    with_om = extension[
        (extension["sample"] == "update")
        & (extension["spec"].isin(["plus_omissions", "plus_omissions_initiations"]))
        & (extension["variable"] == "mu")
    ]
    out["MuMinTWithOmissions"] = f"{with_om['tstat'].min():.2f}"
    mu_ext_rows = extension[
        (extension["sample"] == "update")
        & (extension["spec"] == "mu_ext")
        & (extension["variable"] == "mu")
    ]
    out["MuExtMinT"] = f"{mu_ext_rows['tstat'].min():.2f}"
    out["NCriteriaMet"] = f"{int(scorecard['passed'].sum())}"
    out["NCriteria"] = f"{len(scorecard)}"
    out["SignificanceT"] = f"{SIGNIFICANCE_T:.2f}"
    div = oos[(oos["depvar"] == "dividend") & (oos["spec"] == "plus_omissions")].iloc[0]
    change = 100 * (div["rmse_ratio_to_baseline"] - 1)
    out["OosChangeDividend"] = (
        f"{'raises' if change > 0 else 'lowers'} the dividend-growth RMSE "
        f"by {abs(change):.1f}\\%"
    )
    rob = robustness.set_index(["depvar", "spec"])
    for name, depvar in (
        ("Dividend", "dividend"),
        ("Gdp", "gdp"),
        ("Consumption", "consumption"),
    ):
        r = rob.loc[(depvar, "plus_omissions")]
        out[f"CwT{name}"] = f"{r['clark_west_t']:.2f}"
        out[f"CwP{name}"] = f"{r['clark_west_p']:.2f}"
        out[f"OosRatioExcl{name}"] = f"{r['rmse_ratio_excluding']:.3f}"
    nested = robustness[robustness["spec"] != "mu_ext"]
    n_sig = int((nested["clark_west_p"] < 0.05).sum())
    out["CwSummary"] = (
        f"None of the {len(nested)} specifications that add the omission share "
        "beats the baseline at the 5\\% level"
        if n_sig == 0
        else f"{n_sig} of the {len(nested)} specifications that add the omission "
        "share beat the baseline at the 5\\% level"
    )
    out["NExcludedForecasts"] = (
        f"{int(rob.loc[('dividend', 'plus_omissions'), 'n_excluded'])}"
    )
    out["ExcludedYears"] = _years(calc_extension_regressions.ROBUSTNESS_EXCLUDED_YEARS)
    return out


def omission_rule_numbers(quick, n_undated):
    """Numbers about the correction of the omission rule.

    quick is validate_data's table of suspension starts and quick
    resumptions, by rule and year; n_undated the number of ordinary dividends
    CRSP records without a declaration date.
    """
    out = {"NUndatedDividends": f"{n_undated:,}"}
    for name, rule in (
        ("First", validate_data.FIRST_RULE),
        ("Now", validate_data.CURRENT_RULE),
    ):
        rows = quick[quick["rule"] == rule]
        share = rows["quick"].sum() / max(rows["starts"].sum(), 1)
        out[f"QuickShare{name}"] = f"{100 * share:.1f}"
        out[f"NSuspensionStarts{name}"] = f"{int(rows['starts'].sum()):,}"
    first = quick[quick["rule"] == validate_data.FIRST_RULE].set_index("year")
    worst = first["quick"].idxmax()
    out["QuickWorstYear"] = f"{int(worst)}"
    out["QuickWorstStarts"] = f"{int(first.loc[worst, 'starts'])}"
    out["QuickWorstCount"] = f"{int(first.loc[worst, 'quick'])}"
    out["TolQuickResumptionPct"] = f"{100 * TOL_QUICK_RESUMPTION_MAX:.0f}"
    return out


if __name__ == "__main__":
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    replication = calc_predictive_regressions.load_results(DATA_DIR)
    extension = calc_extension_regressions.load_results(DATA_DIR)
    oos = calc_extension_regressions.load_oos(DATA_DIR)
    omissions = calc_omissions.load_omissions(DATA_DIR)

    table_filter_counts(clean_dividends.load_filter_counts(DATA_DIR))
    table_state_space_params(calc_persistent_component.load_params(DATA_DIR))
    table2_panel_a(replication)
    table4_panel_a(replication)
    table_validation(validate_data.load_checks(DATA_DIR))
    table_extension_regressions(extension)
    table_extension_oos(oos)
    robustness = calc_extension_regressions.load_oos_robustness(DATA_DIR)
    table_extension_oos_robustness(robustness)
    table_extension_scorecard(calc_extension_regressions.load_scorecard(DATA_DIR))
    table_suspension_counts(calc_omissions.load_annual_counts(DATA_DIR))
    hand_check = validate_data.load_hand_check()
    table_suspension_hand_check(hand_check)
    checks = validate_data.load_checks(DATA_DIR)
    findings = finding_numbers(
        clean_dividends.load_filter_counts(DATA_DIR),
        checks,
        pd.read_parquet(DATA_DIR / validate_data.COVERAGE_FILE),
        calc_persistent_component.load_params(DATA_DIR),
        calc_persistent_component.load_states(DATA_DIR),
        calc_extensive_growth.load_states_extensive(DATA_DIR),
        replication,
        extension,
        calc_extension_regressions.load_scorecard(DATA_DIR),
        oos,
        robustness,
        calc_omissions.load_quarterly_index(DATA_DIR),
        calc_omissions.load_annual_counts(DATA_DIR),
    )
    findings.update(
        omission_rule_numbers(
            validate_data.load_quick_resumption(DATA_DIR),
            len(pull_crsp.load_dsedist_undated(DATA_DIR)),
        )
    )
    write_report_numbers(
        clean_dividends.load_dividend_events(DATA_DIR),
        calc_dividend_growth.load_matched_events(DATA_DIR),
        calc_dividend_growth.load_daily_growth(DATA_DIR),
        omissions,
        calc_omissions.load_initiations(DATA_DIR),
        oos,
        pull_crsp.data_source(DATA_DIR),
        replication,
        hand_check,
        findings,
    )
    print(f"Tables written to {OUTPUT_DIR}")
