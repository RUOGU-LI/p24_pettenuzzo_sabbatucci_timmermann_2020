"""Print the numbers needed to explain the validation checks that fail on CRSP data.

This is a diagnostic, not part of the pipeline: run it by hand after `doit`.

    python src/diagnose_discrepancies.py

1. Figure 1 checkpoints. The paper reports 68 announcers on April 24, 2014 and
   $3.6m announced on June 30, 2014. For each checkpoint day we print every
   announcer next to whether it has a prior-year match, to see whether the
   paper's figure counts all announcers or only the matched ones that enter
   the growth rate.

2. Suspension counts. For the firms our rule says started a suspension in
   2008, 2009 and 2020 we print how many are financial firms, how many
   delisted within two years, and how many declared a regular dividend again
   within one year (likely a moved schedule rather than a suspension) or
   within one to three years (a resumption). The largest suspenders by
   prior-year dividend are listed by name so they can be checked by hand.

3. A fixed random sample of financial firms inferred to suspend in 2009, to
   check by hand whether small banks really stopped paying.
"""

from pathlib import Path

import pandas as pd

import calc_dividend_growth
import calc_omissions
import clean_dividends
import pull_crsp
from settings import config

DATA_DIR = Path(config("DATA_DIR"))
CHECKPOINT_DAYS = ["2014-04-24", "2014-06-22", "2014-06-30"]
SUSPENSION_YEARS = [2008, 2009, 2020]

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 20)


def figure1_checkpoints():
    """All announcers on the Figure 1 checkpoint days, matched or not."""
    daily = calc_dividend_growth.load_daily_growth_calendar(DATA_DIR).set_index("date")
    cols = ["n_announcers", "n_matched", "dollars_all", "dollars", "dollars_prior"]
    print("\n=== Figure 1 checkpoints: all announcers vs matched announcers ===")
    print(daily.reindex(pd.to_datetime(CHECKPOINT_DAYS))[cols].to_string())

    matched = calc_dividend_growth.load_matched_events(DATA_DIR)
    june30 = matched[matched["dclrdt"] == pd.Timestamp("2014-06-30")]
    print("\nAnnouncers on 2014-06-30 (paper: $3.6m):")
    print(
        june30[["permno", "comnam", "dollar_div", "matched", "prior_dclrdt"]]
        .sort_values("dollar_div", ascending=False)
        .to_string(index=False)
    )


def suspension_profile():
    """Who are the firms our rule says suspended in 2008, 2009 and 2020?"""
    omissions = calc_omissions.load_omissions(DATA_DIR)
    starts = omissions[omissions["is_spell_start"]].copy()
    starts["year"] = starts["expected_date"].dt.year
    starts = starts[starts["year"].isin(SUSPENSION_YEARS)]

    names = pull_crsp.load_dsenames(DATA_DIR).sort_values("nameendt")
    sic = names.groupby("permno")["siccd"].last()
    delisting = pull_crsp.load_dsedelist(DATA_DIR).groupby("permno")["dlstdt"].min()

    declarations = clean_dividends.load_declarations(DATA_DIR)
    regular = declarations.loc[declarations["has_regular"], ["permno", "dclrdt"]]
    regular = regular.rename(columns={"dclrdt": "next_regular"}).sort_values(
        "next_regular"
    )
    starts = pd.merge_asof(
        starts.sort_values("expected_date"),
        regular,
        left_on="expected_date",
        right_on="next_regular",
        by="permno",
        direction="forward",
    )
    gap = (starts["next_regular"] - starts["expected_date"]).dt.days
    delist_gap = (starts["permno"].map(delisting) - starts["expected_date"]).dt.days
    starts["financial"] = starts["permno"].map(sic).between(6000, 6999)
    starts["paid_again_within_1y"] = gap <= 365
    starts["paid_again_in_1y_to_3y"] = gap.between(366, 1095)
    starts["delisted_within_2y"] = delist_gap.between(0, 730)

    print(
        "\n=== Inferred suspending firms (paper 2023: 78 in 2008, 76 in 2009, 198 in 2020) ==="
    )
    flags = [
        "financial",
        "paid_again_within_1y",
        "paid_again_in_1y_to_3y",
        "delisted_within_2y",
    ]
    summary = starts.groupby("year").agg(
        firms=("permno", "size"), **{flag: (flag, "sum") for flag in flags}
    )
    print(summary.to_string())

    for year in SUSPENSION_YEARS[:2]:
        top = starts[starts["year"] == year].nlargest(12, "dollars_prior")
        top = top.assign(
            prior_dividend_musd=(top["dollars_prior"] / 1e6).round(1),
            expected=top["expected_date"].dt.date,
            next_regular=top["next_regular"].dt.date,
        )
        print(f"\nLargest inferred suspenders in {year}:")
        print(
            top[
                [
                    "comnam",
                    "expected",
                    "prior_dividend_musd",
                    "financial",
                    "next_regular",
                ]
            ].to_string(index=False)
        )


def financial_sample(year=2009, n=10, seed=0):
    """A random sample of financial firms our rule says suspended in a year.

    About half of the inferred 2008-09 suspenders are financial firms, many of
    them small banks. Searching the news for a few of these names (for example
    "<name> suspends dividend 2009") shows whether they really stopped paying.
    """
    omissions = calc_omissions.load_omissions(DATA_DIR)
    starts = omissions[
        omissions["is_spell_start"] & (omissions["expected_date"].dt.year == year)
    ]
    names = pull_crsp.load_dsenames(DATA_DIR).sort_values("nameendt")
    sic = names.groupby("permno")["siccd"].last()
    starts = starts[starts["permno"].map(sic).between(6000, 6999)]
    sample = starts.sample(n=min(n, len(starts)), random_state=seed)
    sample = sample.assign(
        expected=sample["expected_date"].dt.date,
        prior_dividend_musd=(sample["dollars_prior"] / 1e6).round(2),
    )
    print(
        f"\nRandom sample of {len(sample)} financial firms inferred to suspend in {year}:"
    )
    print(
        sample[["permno", "comnam", "expected", "prior_dividend_musd"]]
        .sort_values("comnam")
        .to_string(index=False)
    )


if __name__ == "__main__":
    figure1_checkpoints()
    suspension_profile()
    financial_sample()
