"""Unit tests for the extension regressions (calc_extension_regressions.py).

The scorecard decides whether the extension "worked", and the out-of-sample
split decides what counts as a forecast, so both are tested on hand-built
inputs with a known answer.
"""

import numpy as np
import pandas as pd
import pytest

import calc_extension_regressions as cer
from settings import OOS_START_DATE, PAPER_END_DATE, SIGNIFICANCE_T


def _in_sample(omission_t, adj_r2_with, adj_r2_without=0.10):
    rows = [
        {
            "sample": "update",
            "depvar": "dividend",
            "spec": "baseline",
            "variable": "mu",
            "coef": 0.5,
            "tstat": 3.0,
            "adj_r2": adj_r2_without,
        },
        {
            "sample": "update",
            "depvar": "dividend",
            "spec": "plus_omissions",
            "variable": "omission_share",
            "coef": np.sign(omission_t) * 0.1,
            "tstat": omission_t,
            "adj_r2": adj_r2_with,
        },
    ]
    return pd.DataFrame(rows)


def _oos(ratio):
    return pd.DataFrame(
        [
            {
                "depvar": "dividend",
                "spec": "plus_omissions",
                "rmse_ratio_to_baseline": ratio,
            }
        ]
    )


def test_scorecard_passes_when_all_three_criteria_hold():
    card = cer.build_scorecard(_in_sample(-SIGNIFICANCE_T - 0.5, 0.12), _oos(0.95))
    assert card["passed"].tolist() == [True, True, True]


def test_scorecard_fails_each_criterion_on_its_own():
    card = cer.build_scorecard(_in_sample(-SIGNIFICANCE_T + 0.4, 0.09), _oos(1.01))
    assert card["passed"].tolist() == [False, False, False]
    # A significant but positive coefficient does not count as success.
    card = cer.build_scorecard(_in_sample(SIGNIFICANCE_T + 1.0, 0.12), _oos(0.95))
    assert card["passed"].tolist() == [False, True, True]


def test_out_of_sample_coefficients_never_see_post_sample_targets(monkeypatch):
    """Training uses only rows whose target quarter ends by PAPER_END_DATE.

    y = 2x before the cutoff and y = 2x + 10 after it. If any post-cutoff row
    leaked into training, the forecast errors would not all equal 10.
    """
    quarters = pd.date_range("2005-03-31", "2020-12-31", freq="QE")
    x = pd.Series(np.linspace(-1.0, 1.0, len(quarters)), index=quarters, name="mu")
    target = quarters + pd.offsets.QuarterEnd(1)
    y = pd.Series(2.0 * x.to_numpy(), index=quarters)
    y[target > pd.Timestamp(PAPER_END_DATE)] += 10.0

    monkeypatch.setattr(cer, "build_dataset", lambda *args: (y, x.to_frame()))
    out = cer.run_out_of_sample(None, None, None, None)

    n_test = int((target >= pd.Timestamp(OOS_START_DATE)).sum())
    assert (out["n_forecasts"] == n_test).all()
    assert out["rmse"].to_numpy() == pytest.approx(10.0)
    assert out["rmse_ratio_to_baseline"].to_numpy() == pytest.approx(1.0)


def test_clark_west_separates_real_gains_from_estimation_noise():
    """A bigger model with a real signal wins; one that only adds noise does not.

    The Clark-West adjustment exists because a nested model that adds a useless
    regressor still looks worse on raw MSE. With the adjustment its statistic
    should sit near zero, while a genuine improvement shows up clearly.
    """
    rng = np.random.default_rng(0)
    n = 2000
    signal, noise, extra = rng.normal(size=(3, n))
    y = 0.5 * signal + noise
    small = np.zeros(n)
    real_gain, _ = cer.clark_west(y - small, y - 0.5 * signal, small, 0.5 * signal)
    useless = 0.1 * extra
    noise_gain, _ = cer.clark_west(y - small, y - useless, small, useless)
    assert real_gain > 3
    assert abs(noise_gain) < 2


def test_robustness_ratio_drops_the_excluded_year():
    """The ratio without 2020 uses only the other forecast quarters."""
    dates = pd.date_range("2017-03-31", "2024-12-31", freq="QE")
    in_2020 = dates.year == 2020
    base_error = np.ones(len(dates))
    better_in_2020 = np.where(in_2020, 0.5, 1.0)
    forecasts = pd.concat(
        [
            pd.DataFrame(
                {
                    "depvar": "dividend",
                    "spec": spec,
                    "date": dates,
                    "y": 0.0,
                    "forecast": -err,
                    "error": err,
                }
            )
            for spec, err in (
                ("baseline", base_error),
                ("plus_omissions", better_in_2020),
            )
        ],
        ignore_index=True,
    )
    out = cer.out_of_sample_robustness(forecasts, excluded_years=(2020,)).iloc[0]
    assert out["n_excluded"] == int(in_2020.sum()) == 4
    assert out["rmse_ratio_excluding"] == pytest.approx(1.0)
    full = cer.summarize_out_of_sample(forecasts)
    assert full.set_index("spec").loc["plus_omissions", "rmse_ratio_to_baseline"] < 1


def test_clark_west_only_for_specifications_nested_in_the_baseline():
    """mu_ext replaces the persistent component, so it is not nested in the
    baseline: no Clark-West statistic, but the RMSE ratio is still reported."""
    dates = pd.date_range("2017-03-31", "2024-12-31", freq="QE")
    rng = np.random.default_rng(1)
    forecasts = pd.concat(
        [
            pd.DataFrame(
                {
                    "depvar": "dividend",
                    "spec": spec,
                    "date": dates,
                    "y": 0.0,
                    "forecast": f,
                    "error": -f,
                }
            )
            for spec, f in (
                ("baseline", rng.normal(size=len(dates))),
                ("plus_omissions", rng.normal(size=len(dates))),
                ("mu_ext", rng.normal(size=len(dates))),
            )
        ],
        ignore_index=True,
    )
    out = cer.out_of_sample_robustness(forecasts).set_index("spec")
    assert np.isfinite(out.loc["plus_omissions", "clark_west_t"])
    assert np.isnan(out.loc["mu_ext", "clark_west_t"])
    assert np.isnan(out.loc["mu_ext", "clark_west_p"])
    assert np.isfinite(out.loc["mu_ext", "rmse_ratio_excluding"])
