"""Check the data, not just the code.

Unit tests tell us the code does what we meant. They cannot tell us that we
pulled the right thing or that a filter silently removed half the sample.
This script compares our data with things we did not produce, and writes
every result to a table that the report prints.

Kinds of check
--------------
identity        accounting relations that must hold exactly
reconciliation  our bottom-up dollars against the dividends implied by the
                CRSP value-weighted index (an independent route to the same
                quantity)
coverage        behaviour through time: every year must have announcements
                on nearly every trading day
paper           numbers printed in the paper: the sample size and the three
                Figure 1 checkpoints
extension       our CRSP-inferred suspension counts against the
                hand-collected counts of Pettenuzzo, Sabbatucci and
                Timmermann (2023), a hand check of inferred suspensions
                against company filings (data_manual/), and how often an
                inferred suspension is followed by a regular dividend within
                a quarter of being detected (a sign that CRSP lost or
                misdated a declaration)

Tolerances come from settings.py. They were fixed before any result existed,
except the two settings.py marks as added after the first run on CRSP data.
"paper" and "extension" checks need real CRSP data and are marked not
applicable when the pipeline runs on synthetic data; the quick-resumption
check is a property of the data and runs on both.

This script records results; it does not stop the pipeline. The pytest file
test_validation.py asserts that every applicable check passed.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import calc_dividend_growth
import calc_omissions
import clean_dividends
import paper_values
import pull_crsp
from settings import (
    DAYS_IN_YEAR,
    END_DATE,
    MATCH_WINDOW_DAYS,
    OMISSION_LATE_DAYS,
    PAPER_END_DATE,
    START_DATE,
    SUSPENSION_YEARS_AT_LEAST,
    SUSPENSION_YEARS_WITHIN_TOL,
    TOL_CHECKPOINT_ANNOUNCERS_ABS,
    TOL_CHECKPOINT_DOLLARS_REL,
    TOL_CHECKPOINT_GROWTH_ABS,
    TOL_COVERAGE_MIN_SHARE,
    TOL_OBS_COUNT_REL,
    TOL_QUICK_RESUMPTION_MAX,
    TOL_SUSPENSION_COUNT_REL,
    TOL_TOPDOWN_GROWTH_CORR_MIN,
    TOL_TOPDOWN_RATIO_RANGE,
    config,
)

DATA_DIR = Path(config("DATA_DIR"))
OUTPUT_DIR = Path(config("OUTPUT_DIR"))
MANUAL_DATA_DIR = Path(config("MANUAL_DATA_DIR"))
HAND_CHECK_FILE = "suspension_hand_check.csv"
CHECKS_FILE = "validation_checks.parquet"
RECONCILIATION_FILE = "validation_annual_reconciliation.parquet"
COVERAGE_FILE = "validation_annual_coverage.parquet"
QUICK_RESUMPTION_FILE = "validation_quick_resumption.parquet"
FIRST_RULE = "declarations only (before the date correction)"
CURRENT_RULE = "declarations and ex-dates (current)"


def _check(kind, name, value, benchmark, tolerance, passed, applicable=True):
    """One row of the validation table."""
    return {
        "kind": kind,
        "check": name,
        "value": float(value) if value is not None else np.nan,
        "benchmark": float(benchmark) if benchmark is not None else np.nan,
        "tolerance": tolerance,
        "passed": bool(passed) if applicable else False,
        "applicable": bool(applicable),
    }


def _within_rel(value, benchmark, tol):
    """True if value is within tol (relative) of benchmark."""
    return abs(value - benchmark) <= tol * abs(benchmark)


def annual_reconciliation(calendar_daily, topdown):
    """Annual dollars announced (bottom-up) against dollars paid (top-down)."""
    bottom = calendar_daily.set_index("date")["dollars_all"].resample("YE").sum()
    top = topdown.set_index("date")["div_dollars"].resample("YE").sum()
    df = pd.DataFrame({"bottom_up": bottom, "top_down": top}).dropna()
    df = df[(df.index >= START_DATE) & (df.index <= END_DATE)]
    df["ratio"] = df["bottom_up"] / df["top_down"]
    df["bottom_up_growth"] = np.log(df["bottom_up"]).diff()
    df["top_down_growth"] = np.log(df["top_down"]).diff()
    df.index = df.index.year
    df.index.name = "year"
    return df.reset_index()


def annual_coverage(daily):
    """Per year: share of trading days with a growth rate, median announcers."""
    df = daily[(daily["date"] >= START_DATE) & (daily["date"] <= END_DATE)]
    grouped = df.groupby(df["date"].dt.year)
    out = pd.DataFrame(
        {
            "trading_days": grouped["date"].size(),
            "share_with_growth": grouped["log_growth"].apply(
                lambda s: s.notna().mean()
            ),
            "median_announcers": grouped["n_announcers"].median(),
            "median_matched": grouped["n_matched"].median(),
        }
    )
    out.index.name = "year"
    return out.reset_index()


def identity_checks(events, matched, calendar_daily, daily):
    """Accounting relations that must hold exactly."""
    firm_total = events["dollar_div"].sum()
    day_total = calendar_daily["dollars_all"].sum()
    return [
        _check(
            "identity",
            "Daily dollars add up to firm-level dollars",
            day_total / firm_total,
            1.0,
            "relative 1e-9",
            abs(day_total / firm_total - 1.0) < 1e-9,
        ),
        _check(
            "identity",
            "Matched announcers never exceed announcers",
            int((daily["n_matched"] > daily["n_announcers"]).sum()),
            0,
            "exact",
            (daily["n_matched"] <= daily["n_announcers"]).all(),
        ),
        _check(
            "identity",
            "One row per firm and declaration date",
            int(events.duplicated(["permno", "dclrdt"]).sum()),
            0,
            "exact",
            not events.duplicated(["permno", "dclrdt"]).any(),
        ),
        _check(
            "identity",
            "Every match is within the matching window",
            int(matched["matched"].sum()),
            int(matched["matched"].sum()),
            "exact",
            (
                (matched["dclrdt"] - matched["prior_dclrdt"])
                .dropna()
                .dt.days.between(
                    DAYS_IN_YEAR - MATCH_WINDOW_DAYS, DAYS_IN_YEAR + MATCH_WINDOW_DAYS
                )
            ).all(),
        ),
    ]


def reconciliation_checks(reconciliation):
    """Bottom-up announced dollars against top-down paid dollars."""
    low, high = TOL_TOPDOWN_RATIO_RANGE
    median_ratio = reconciliation["ratio"].median()
    growth = reconciliation[["bottom_up_growth", "top_down_growth"]].dropna()
    corr = growth.corr().iloc[0, 1]
    return [
        _check(
            "reconciliation",
            "Median annual ratio, bottom-up to top-down dollars",
            median_ratio,
            np.nan,
            f"between {low} and {high}",
            low <= median_ratio <= high,
        ),
        _check(
            "reconciliation",
            "Correlation of annual growth, bottom-up and top-down",
            corr,
            np.nan,
            f"at least {TOL_TOPDOWN_GROWTH_CORR_MIN}",
            corr >= TOL_TOPDOWN_GROWTH_CORR_MIN,
        ),
    ]


def coverage_checks(coverage):
    """Every year must have growth rates on nearly all trading days."""
    worst = coverage["share_with_growth"].min()
    return [
        _check(
            "coverage",
            "Lowest yearly share of trading days with a growth rate",
            worst,
            np.nan,
            f"at least {TOL_COVERAGE_MIN_SHARE}",
            worst >= TOL_COVERAGE_MIN_SHARE,
        )
    ]


def paper_checks(events, calendar_daily, real_data):
    """Sample size and Figure 1 checkpoints printed in the paper."""
    rows = []
    in_paper_sample = events[events["dclrdt"] <= PAPER_END_DATE]
    target = paper_values.N_DECLARED_DIVIDENDS_POST_1964
    rows.append(
        _check(
            "paper",
            "Declared dividends, 1964-2016",
            len(in_paper_sample),
            target,
            f"relative {TOL_OBS_COUNT_REL}",
            _within_rel(len(in_paper_sample), target, TOL_OBS_COUNT_REL),
            real_data,
        )
    )
    by_day = calendar_daily.set_index("date")
    for day, target in paper_values.FIGURE1.items():
        date = pd.Timestamp(day)
        row = by_day.loc[date] if date in by_day.index else None
        for field, column, tol_text, rule in [
            (
                "dollars",
                "dollars",
                f"relative {TOL_CHECKPOINT_DOLLARS_REL}",
                lambda v, b: _within_rel(v, b, TOL_CHECKPOINT_DOLLARS_REL),
            ),
            (
                "n_announcers",
                "n_matched",
                f"absolute {TOL_CHECKPOINT_ANNOUNCERS_ABS}",
                lambda v, b: abs(v - b) <= TOL_CHECKPOINT_ANNOUNCERS_ABS,
            ),
            (
                "gross_growth",
                "gross_growth",
                f"absolute {TOL_CHECKPOINT_GROWTH_ABS}",
                lambda v, b: abs(v - b) <= TOL_CHECKPOINT_GROWTH_ABS,
            ),
        ]:
            if field not in target:
                continue
            value = row[column] if row is not None else np.nan
            ok = row is not None and not pd.isna(value) and rule(value, target[field])
            rows.append(
                _check(
                    "paper",
                    f"Figure 1, {day}: {field} (matched firms)",
                    value,
                    target[field],
                    tol_text,
                    ok,
                    real_data,
                )
            )
    return rows


def load_hand_check(manual_dir=MANUAL_DATA_DIR):
    """Inferred suspensions checked by hand against company filings."""
    return pd.read_csv(Path(manual_dir) / HAND_CHECK_FILE)


def extension_checks(annual_counts, omissions, hand_check, real_data):
    """CRSP-inferred suspending firms against hand-collected counts and filings.

    2020 must be within TOL_SUSPENSION_COUNT_REL of the hand-collected count.
    For 2008 and 2009 the recorded expected outcome is that our count is at
    least the hand-collected count (see settings.py for why). Every firm in
    the hand-check file must still be flagged by the rule in its year and be
    confirmed by its filings.
    """
    published = paper_values.PST2023_SUSPENDERS
    keys = {2008: "2008", 2009: "2009", 2020: "2020_jan_to_sep"}
    by_year = annual_counts.set_index("year")["n_suspending_firms"]
    rows = []
    for year in SUSPENSION_YEARS_WITHIN_TOL:
        value = by_year.get(year, np.nan)
        benchmark = published[keys[year]]
        rows.append(
            _check(
                "extension",
                f"Suspending firms in {year}",
                value,
                benchmark,
                f"relative {TOL_SUSPENSION_COUNT_REL}",
                not pd.isna(value)
                and _within_rel(value, benchmark, TOL_SUSPENSION_COUNT_REL),
                real_data,
            )
        )
    for year in SUSPENSION_YEARS_AT_LEAST:
        value = by_year.get(year, np.nan)
        benchmark = published[keys[year]]
        rows.append(
            _check(
                "extension",
                f"Suspending firms in {year}",
                value,
                benchmark,
                "at least the hand-collected count",
                not pd.isna(value) and value >= benchmark,
                real_data,
            )
        )
    starts = omissions[omissions["is_spell_start"]]
    flagged = set(zip(starts["permno"], starts["expected_date"].dt.year))
    found = hand_check.apply(
        lambda r: (r["permno"], r["year"]) in flagged and r["confirmed"] == "yes",
        axis=1,
    )
    rows.append(
        _check(
            "extension",
            "Hand-checked suspenders flagged by the rule and confirmed by filings",
            int(found.sum()),
            len(hand_check),
            "all of them",
            bool(found.all()),
            real_data,
        )
    )
    return rows


def quick_resumption_table(omissions, matched, declarations, ex_dates, dsenames):
    """Suspension starts followed by a regular dividend soon after, by year.

    For the current rule and for the rule before the correction for CRSP's
    declaration dates (declarations only, expectations from any regular
    dividend; version 2 in the README). In both
    cases "followed by a regular dividend" looks at declarations and
    ex-dates, so the two rows are measured the same way. Years are those of
    the expected date, as in the annual suspension counts.
    """
    first_run = calc_omissions.infer_omissions(
        calc_omissions.build_expectations(
            matched, declarations, dsenames, recurring_only=False
        )
    )
    frames = []
    for rule, om in [(FIRST_RULE, first_run), (CURRENT_RULE, omissions)]:
        starts = om[om["is_spell_start"]]
        quick = calc_omissions.quick_resumptions(starts, declarations, ex_dates)
        by_year = (
            pd.DataFrame({"year": starts["expected_date"].dt.year, "quick": quick})
            .groupby("year")
            .agg(starts=("quick", "size"), quick=("quick", "sum"))
            .reset_index()
        )
        frames.append(by_year.assign(rule=rule))
    table = pd.concat(frames, ignore_index=True)
    table["quick"] = table["quick"].astype(int)
    return table[["rule", "year", "starts", "quick"]]


def quick_resumption_checks(table):
    """At most TOL_QUICK_RESUMPTION_MAX of suspension starts resume soon after."""
    current = table[table["rule"] == CURRENT_RULE]
    share = current["quick"].sum() / max(current["starts"].sum(), 1)
    return [
        _check(
            "extension",
            "Suspension starts followed by a regular dividend within "
            f"{OMISSION_LATE_DAYS} days",
            share,
            np.nan,
            f"at most {TOL_QUICK_RESUMPTION_MAX}",
            share <= TOL_QUICK_RESUMPTION_MAX,
        )
    ]


def plot_validation(reconciliation, coverage):
    """Figure with the reconciliation and the coverage through time."""
    fig, axes = plt.subplots(2, 1, figsize=(7, 6))
    axes[0].plot(
        reconciliation["year"],
        reconciliation["bottom_up"] / 1e9,
        color="#1f4e79",
        label="Bottom-up: announced by common stocks",
    )
    axes[0].plot(
        reconciliation["year"],
        reconciliation["top_down"] / 1e9,
        color="#7f7f7f",
        label="Top-down: implied by the CRSP index",
    )
    axes[0].set_ylabel("Dividends per year ($ billion)")
    axes[0].set_yscale("log")
    axes[0].set_title("Two independent routes to aggregate dividends")
    axes[0].legend(frameon=False)
    axes[1].plot(coverage["year"], coverage["median_announcers"], color="#1f4e79")
    axes[1].set_ylabel("Median announcers per trading day")
    axes[1].set_title("Coverage through time")
    for ax in axes:
        ax.grid(alpha=0.3)
        ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / "figure_validation.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


def run_validation(data_dir=DATA_DIR):
    """Run every check.

    Returns (checks, reconciliation, coverage, quick_resumption).
    """
    events = clean_dividends.load_dividend_events(data_dir)
    declarations = clean_dividends.load_declarations(data_dir)
    ex_dates = clean_dividends.load_ex_dates(data_dir)
    dsenames = pull_crsp.load_dsenames(data_dir)
    matched = calc_dividend_growth.load_matched_events(data_dir)
    calendar_daily = calc_dividend_growth.load_daily_growth_calendar(data_dir)
    daily = calc_dividend_growth.load_daily_growth(data_dir)
    topdown = calc_dividend_growth.load_topdown_daily(data_dir)
    annual_counts = calc_omissions.load_annual_counts(data_dir)
    omissions = calc_omissions.load_omissions(data_dir)
    real_data = pull_crsp.data_source(data_dir) == "wrds"

    reconciliation = annual_reconciliation(calendar_daily, topdown)
    coverage = annual_coverage(daily)
    quick = quick_resumption_table(omissions, matched, declarations, ex_dates, dsenames)
    rows = (
        identity_checks(events, matched, calendar_daily, daily)
        + reconciliation_checks(reconciliation)
        + coverage_checks(coverage)
        + paper_checks(events, calendar_daily, real_data)
        + extension_checks(annual_counts, omissions, load_hand_check(), real_data)
        + quick_resumption_checks(quick)
    )
    return pd.DataFrame(rows), reconciliation, coverage, quick


def load_checks(data_dir=DATA_DIR):
    """Load the validation table."""
    return pd.read_parquet(Path(data_dir) / CHECKS_FILE)


def load_quick_resumption(data_dir=DATA_DIR):
    """Load the quick-resumption counts by rule and year."""
    return pd.read_parquet(Path(data_dir) / QUICK_RESUMPTION_FILE)


if __name__ == "__main__":
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    checks, reconciliation, coverage, quick = run_validation()
    checks.to_parquet(DATA_DIR / CHECKS_FILE, index=False)
    reconciliation.to_parquet(DATA_DIR / RECONCILIATION_FILE, index=False)
    coverage.to_parquet(DATA_DIR / COVERAGE_FILE, index=False)
    quick.to_parquet(DATA_DIR / QUICK_RESUMPTION_FILE, index=False)
    plot_validation(reconciliation, coverage)
    print(checks.to_string(index=False))
    failed = checks[checks["applicable"] & ~checks["passed"]]
    if len(failed):
        import warnings

        warnings.warn(f"{len(failed)} validation check(s) failed; see the table above.")
