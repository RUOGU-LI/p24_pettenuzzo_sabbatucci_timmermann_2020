"""Unit tests for the extension: omission and initiation inference."""

import pandas as pd

import calc_dividend_growth as cdg
import calc_omissions as co

DATA_END = pd.Timestamp("2012-12-31")


def _names(permno=1, end="2030-01-01", shrcd=11, start="1990-01-01"):
    """Name-history row; `end` is the last date the firm is listed."""
    return {
        "permno": permno,
        "namedt": pd.Timestamp(start),
        "nameendt": pd.Timestamp(end),
        "shrcd": shrcd,
        "exchcd": 1,
        "comnam": f"FIRM {permno}",
    }


def _panel(dates_by_firm, dollars=100.0, regular=True, recurring=None):
    """Cleaned, matched announcements for {permno: [dates]}.

    recurring defaults to regular; set it to False for a dividend of
    unspecified frequency (paid, but not expected to recur).
    """
    recurring = regular if recurring is None else recurring
    rows = [(p, pd.Timestamp(d)) for p, dates in dates_by_firm.items() for d in dates]
    events = pd.DataFrame(rows, columns=["permno", "dclrdt"])
    events["dollar_div"] = dollars
    events["dollar_div_regular"] = dollars if regular else 0.0
    events["dollar_div_recurring"] = dollars if recurring else 0.0
    events["has_regular"] = regular
    events["has_recurring"] = recurring
    events["comnam"] = "FIRM " + events["permno"].astype(str)
    matched = cdg.match_prior_year(events)
    declarations = events[["permno", "dclrdt", "has_regular"]]
    return matched, declarations


def _ex_dates(permno, dates):
    """Ex-dates of regular dividends for one firm."""
    return pd.DataFrame(
        {"permno": permno, "exdt": pd.to_datetime(dates), "has_regular": True}
    )


QUARTERS = ["{}-02-15", "{}-05-15", "{}-08-15", "{}-11-15"]


def _years(*years):
    """Quarterly announcement dates for the given years."""
    return [q.format(y) for y in years for q in QUARTERS]


def test_steady_payer_has_no_omissions():
    """A firm that pays every quarter never triggers an omission."""
    matched, declarations = _panel({1: _years(2007, 2008, 2009, 2010)})
    exp = co.build_expectations(
        matched,
        declarations,
        pd.DataFrame([_names()]),
        data_end=pd.Timestamp("2010-12-31"),
    )
    assert len(exp) > 0
    assert exp["fulfilled"].all()
    assert len(co.infer_omissions(exp)) == 0


def test_suspension_creates_four_omissions_and_one_spell():
    """Paying through 2008 and stopping gives four missed payments in 2009."""
    matched, declarations = _panel({1: _years(2007, 2008)})
    exp = co.build_expectations(
        matched, declarations, pd.DataFrame([_names()]), DATA_END
    )
    omissions = co.infer_omissions(exp)
    assert len(omissions) == 4
    assert omissions["expected_date"].dt.year.eq(2009).all()
    assert omissions["is_spell_start"].sum() == 1
    assert omissions["dollars_prior"].eq(100.0).all()


def test_omission_is_dated_when_the_window_closes():
    """It becomes known OMISSION_LATE_DAYS after the expected date, not before."""
    matched, declarations = _panel({1: _years(2007, 2008)})
    exp = co.build_expectations(
        matched, declarations, pd.DataFrame([_names()]), DATA_END
    )
    omissions = co.infer_omissions(exp)
    lag = (omissions["detection_date"] - omissions["expected_date"]).dt.days
    assert lag.eq(co.OMISSION_LATE_DAYS).all()


def test_dividend_moved_by_two_months_is_not_an_omission():
    """Exelon-type case: from 2008 on, the board meets two months later.

    With a symmetric 45-day window the February 2008 expectation would be
    missed; with the late side extended it is met by the April declaration.
    """
    dates = _years(2006, 2007) + [
        "2008-04-15",
        "2008-07-15",
        "2008-10-15",
        "2009-01-15",
    ]
    matched, declarations = _panel({1: dates})
    exp = co.build_expectations(
        matched,
        declarations,
        pd.DataFrame([_names()]),
        data_end=pd.Timestamp("2009-03-31"),
    )
    assert len(exp) == 4
    assert len(co.infer_omissions(exp)) == 0


def test_dividend_more_than_a_quarter_late_is_an_omission():
    """Nothing from 45 days before to 100 days after the due date: an omission."""
    dates = _years(2006, 2007) + ["2008-02-15", "2008-09-15"]
    matched, declarations = _panel({1: dates})
    exp = co.build_expectations(
        matched,
        declarations,
        pd.DataFrame([_names()]),
        data_end=pd.Timestamp("2008-12-31"),
    )
    omissions = co.infer_omissions(exp)
    assert omissions["expected_date"].tolist() == [pd.Timestamp("2008-05-14")]


def test_single_skipped_quarter_and_cut_to_semi_annual_are_not_omissions():
    """Known limit: the measure catches suspensions, not every missed payment.

    The late window (100 days) is longer than a quarter and one declaration
    can fulfil two expectations, so the next declaration covers the gap. With
    a symmetric 45-day window the same panels give one and two omissions.
    """
    skipped = [d for d in _years(2006, 2007, 2008, 2009) if d != "2008-05-15"]
    semi_annual = _years(2006, 2007) + [
        "2008-02-15",
        "2008-08-15",
        "2009-02-15",
        "2009-08-15",
    ]
    for dates, n_symmetric in [(skipped, 1), (semi_annual, 2)]:
        matched, declarations = _panel({1: dates})
        names = pd.DataFrame([_names()])
        data_end = pd.Timestamp("2009-08-31")
        exp = co.build_expectations(matched, declarations, names, data_end)
        assert len(co.infer_omissions(exp)) == 0
        exp = co.build_expectations(
            matched, declarations, names, data_end, late_days=45
        )
        assert len(co.infer_omissions(exp)) == n_symmetric


def test_delisted_firm_is_not_an_omission():
    """A firm acquired in early 2009 stops announcing, but it did not omit."""
    matched, declarations = _panel({1: _years(2007, 2008)})
    names = pd.DataFrame([_names(end="2009-01-31")])
    exp = co.build_expectations(matched, declarations, names, DATA_END)
    assert len(co.infer_omissions(exp)) == 0


def test_one_off_payer_creates_no_expectation():
    """Without a second year of payments the firm is not an established payer."""
    matched, declarations = _panel({1: _years(2008)})
    exp = co.build_expectations(
        matched, declarations, pd.DataFrame([_names()]), DATA_END
    )
    assert len(exp) == 0


def test_special_dividend_creates_no_expectation():
    """Nobody expects last year's special dividend to recur."""
    matched, declarations = _panel({1: ["2007-12-01", "2008-12-01"]}, regular=False)
    exp = co.build_expectations(
        matched, declarations, pd.DataFrame([_names()]), DATA_END
    )
    assert len(exp) == 0


def test_declaration_without_price_still_fulfils():
    """A dividend dropped from the growth series for lack of a price was still paid."""
    matched, declarations = _panel({1: _years(2007, 2008)})
    extra = pd.DataFrame(
        {"permno": 1, "dclrdt": pd.to_datetime(_years(2009)), "has_regular": True}
    )
    declarations = pd.concat([declarations, extra], ignore_index=True)
    exp = co.build_expectations(
        matched, declarations, pd.DataFrame([_names()]), DATA_END
    )
    assert exp["fulfilled"].all()


def test_dividend_without_declaration_date_still_fulfils():
    """CRSP sometimes records dividends without a declaration date.

    The firm pays every quarter, but none of its 2009 dividends has a
    declaration date, so they are not in the announcement table either.
    Counting declarations only, 2009 looks like a suspension; the ex-dates
    show the dividends were paid.
    """
    matched, declarations = _panel({1: _years(2007, 2008)})
    names = pd.DataFrame([_names()])
    data_end = pd.Timestamp("2010-03-31")
    exp = co.build_expectations(matched, declarations, names, data_end)
    assert len(co.infer_omissions(exp)) == 4
    ex_2009 = _ex_dates(1, ["2009-03-01", "2009-06-01", "2009-09-01", "2009-12-01"])
    exp = co.build_expectations(
        matched, declarations, names, data_end, ex_dates=ex_2009
    )
    assert len(co.infer_omissions(exp)) == 0


def test_misdated_declaration_with_ex_date_in_window_fulfils():
    """AT&T-type case: the November 2009 dividend is recorded as declared in
    August, before the window opens, but it goes ex in November."""
    dates = _years(2007, 2008) + ["2009-02-15", "2009-05-15", "2009-08-15"]
    matched, declarations = _panel({1: dates + ["2009-08-20"]})
    names = pd.DataFrame([_names()])
    data_end = pd.Timestamp("2010-02-28")
    ex_dates = _ex_dates(1, ["2009-03-01", "2009-06-01", "2009-09-01", "2009-11-30"])
    # Without ex-dates, the misdated declaration is consumed by the August
    # expectation and November looks missed.
    exp = co.build_expectations(matched, declarations, names, data_end, late_days=45)
    assert len(co.infer_omissions(exp)) == 1
    exp = co.build_expectations(
        matched, declarations, names, data_end, late_days=45, ex_dates=ex_dates
    )
    assert len(co.infer_omissions(exp)) == 0


def test_unspecified_frequency_dividend_creates_no_expectation():
    """Kroger-type case: a one-off payment of unspecified frequency.

    It counts as paid but must not create an expectation, otherwise its
    anniversary becomes a large false omission.
    """
    quarterly, declarations = _panel({1: _years(2006, 2007, 2008, 2009)})
    one_off, one_off_decl = _panel(
        {1: ["2007-09-26", "2008-09-26"]}, dollars=5000.0, recurring=False
    )
    matched = pd.concat([quarterly, one_off], ignore_index=True)
    declarations = pd.concat([declarations, one_off_decl], ignore_index=True)
    names = pd.DataFrame([_names()])
    exp = co.build_expectations(
        matched, declarations, names, pd.Timestamp("2010-06-30")
    )
    assert exp["dollars_prior"].max() == 100.0
    old_rule = co.build_expectations(
        matched,
        declarations,
        names,
        pd.Timestamp("2010-06-30"),
        recurring_only=False,
    )
    assert old_rule["dollars_prior"].max() == 5000.0


def test_quick_resumption_flags_a_dividend_soon_after_detection():
    """An omission followed by a regular dividend within a quarter is flagged;
    a firm that stays silent is not."""
    matched, declarations = _panel({1: _years(2007, 2008), 2: _years(2007, 2008)})
    late_payer = pd.DataFrame(
        {"permno": 1, "dclrdt": pd.to_datetime(["2009-07-01"]), "has_regular": True}
    )
    declarations = pd.concat([declarations, late_payer], ignore_index=True)
    names = pd.DataFrame([_names(1), _names(2)])
    exp = co.build_expectations(
        matched, declarations, names, pd.Timestamp("2009-06-30")
    )
    omissions = co.infer_omissions(exp)
    starts = omissions[omissions["is_spell_start"]]
    quick = co.quick_resumptions(starts, declarations)
    assert dict(zip(starts["permno"], quick)) == {1: True, 2: False}


def test_unresolved_expectations_are_left_out():
    """Expectations whose window closes after the data end are not judged."""
    matched, declarations = _panel({1: _years(2007, 2008)})
    exp = co.build_expectations(
        matched,
        declarations,
        pd.DataFrame([_names()]),
        data_end=pd.Timestamp("2009-03-01"),
    )
    assert (exp["detection_date"] <= pd.Timestamp("2009-03-01")).all()
    assert len(co.infer_omissions(exp)) == 0


def test_undated_earlier_dividend_is_not_mistaken_for_an_initiation():
    """A firm whose 2004 dividends lack declaration dates did not initiate in 2005."""
    matched, declarations = _panel({1: _years(2005)})
    names = pd.DataFrame([_names(1, start="1990-01-01")])
    start = pd.Timestamp("1990-01-01")
    assert len(co.infer_initiations(matched, declarations, names, start)) == 1
    init = co.infer_initiations(
        matched,
        declarations,
        names,
        start,
        ex_dates=_ex_dates(1, ["2004-09-01", "2004-12-01"]),
    )
    assert len(init) == 0


def test_initiation_requires_a_long_silence_and_a_long_listing():
    """A first dividend years after listing is an initiation; a recent IPO's is not."""
    matched, declarations = _panel({1: _years(2005), 2: _years(2005)})
    names = pd.DataFrame([_names(1, start="1990-01-01"), _names(2, start="2004-12-01")])
    init = co.infer_initiations(
        matched, declarations, names, data_start=pd.Timestamp("1990-01-01")
    )
    assert init["permno"].tolist() == [1]
    assert init["dclrdt"].iloc[0] == pd.Timestamp("2005-02-15")
    assert not init["is_resumption"].iloc[0]
