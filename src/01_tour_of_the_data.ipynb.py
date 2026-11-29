# ---
# jupyter:
#   jupytext:
#     text_representation:
#       extension: .py
#       format_name: percent
#       format_version: '1.3'
#       jupytext_version: 1.18.1
#   kernelspec:
#     display_name: Python 3
#     language: python
#     name: python3
# ---

# %% [markdown]
# # A tour of the data and the analysis
#
# This notebook walks through the pipeline that replicates and extends
# Pettenuzzo, Sabbatucci and Timmermann (2020), *Cash Flow News and Stock
# Price Dynamics*. Every table it loads is built by `doit`; nothing is
# computed here that the pipeline does not already compute.
#
# The order follows the pipeline: cleaned announcements, the daily growth
# series, the persistent component, and the extension on omitted dividends.

# %%
"""A tour of the cleaned data and the analysis.

Loads the tables that `doit` builds (announcements, daily growth, persistent
component, regressions, omissions) and shows each one briefly. It computes
nothing that the pipeline does not already compute.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

import calc_dividend_growth
import calc_extensive_growth
import calc_omissions
import calc_persistent_component
import calc_predictive_regressions
import clean_dividends
import pull_crsp
from settings import PAPER_END_DATE, START_DATE, config

DATA_DIR = Path(config("DATA_DIR"))
print("Data source:", pull_crsp.data_source(DATA_DIR))

# %% [markdown]
# ## 1. Cleaned dividend announcements
#
# One row per firm and declaration date. `dollar_div` is the dividend per
# share times shares outstanding on the last trading day on or before the
# declaration.

# %%
events = clean_dividends.load_dividend_events(DATA_DIR)
events.head()

# %% [markdown]
# Each cleaning step can only remove rows. This table is the first place to
# look if the sample size looks wrong.

# %%
clean_dividends.load_filter_counts(DATA_DIR)

# %% [markdown]
# ## 2. Year-over-year matching
#
# Every announcement is matched to the same firm's announcement closest to
# one year earlier. Unmatched announcements are mostly the first year of a
# firm's dividend history.

# %%
matched = calc_dividend_growth.load_matched_events(DATA_DIR)
gap = (matched["dclrdt"] - matched["prior_dclrdt"]).dt.days.dropna()
print(f"Matched: {matched['matched'].mean():.1%} of announcements")
gap.plot.hist(bins=91, title="Days between an announcement and its prior-year match")
plt.xlabel("Days")
plt.show()

# %% [markdown]
# ## 3. Daily bottom-up dividend growth
#
# The number of announcers varies a lot from day to day, which is why the raw
# growth rate is so noisy.

# %%
daily = calc_dividend_growth.load_daily_growth(DATA_DIR)
sample = daily[(daily["date"] >= START_DATE) & (daily["date"] <= PAPER_END_DATE)]
sample[["n_announcers", "n_matched", "log_growth"]].describe()

# %%
fig, axes = plt.subplots(2, 1, figsize=(9, 6), sharex=True)
axes[0].plot(sample["date"], sample["n_announcers"], linewidth=0.3)
axes[0].set_title("Firms announcing per trading day")
axes[1].plot(sample["date"], sample["log_growth"], linewidth=0.3)
axes[1].set_title("Log dividend growth, year over year")
plt.tight_layout()
plt.show()

# %% [markdown]
# ## 4. The persistent component
#
# The state-space model separates a slow-moving component from daily noise.
# The Gaussian model without jumps reacts to outliers; the robust filter does
# not.

# %%
states = calc_persistent_component.load_states(DATA_DIR)
params = calc_persistent_component.load_params(DATA_DIR)
params.pivot(index=["model", "sample"], columns="parameter", values="value")

# %%
fig, ax = plt.subplots(figsize=(9, 4))
for model in ("nojump", "robust"):
    series = calc_persistent_component.select_state(states, model, "paper", "smoothed")
    ax.plot(series.index, series, label=model, linewidth=0.8)
ax.axhline(0, color="black", linewidth=0.5)
ax.set_title("Persistent component of dividend growth")
ax.legend()
plt.show()

# %% [markdown]
# ## 5. Does it predict?
#
# The coefficient on the persistent component in the regressions of Table II
# (dividend growth) and Table IV (GDP and consumption growth).

# %%
results = calc_predictive_regressions.load_results(DATA_DIR)
results[results["variable"] == "mu"][
    ["table", "sample", "spec", "coef", "tstat", "r2", "nobs"]
]

# %% [markdown]
# ## 6. Extension: firms that stopped paying
#
# The growth rate above only sees firms that announce in both years. Here we
# infer omissions from CRSP as expected announcements that never arrived.

# %%
omissions = calc_omissions.load_omissions(DATA_DIR)
print(
    f"{len(omissions):,} missed payments by "
    f"{int(omissions['is_spell_start'].sum()):,} suspending firms"
)
omissions.sort_values("dollars_prior", ascending=False).head(10)

# %%
index = calc_omissions.load_quarterly_index(DATA_DIR).set_index("date")
(
    100 * index.loc[str(START_DATE.year) :, ["omission_share", "omission_share_dollar"]]
).plot(figsize=(9, 4), title="Omitted dividends as a share of expected dividends (%)")
plt.show()

# %% [markdown]
# Growth including omissions puts the omitted firm's prior-year dividend in
# the denominator with nothing in the numerator.

# %%
states_ext = calc_extensive_growth.load_states_extensive(DATA_DIR)
base = calc_persistent_component.select_state(states, "robust", "update", "smoothed")
ext = calc_persistent_component.select_state(
    states_ext[states_ext["dating"] == "realtime"], "robust", "update", "smoothed"
)
gap = (base - ext).dropna()
print("Largest gap between the two measures:", gap.idxmax().date(), round(gap.max(), 4))
pd.DataFrame({"paper": base, "with omissions": ext}).loc["2005":].plot(
    figsize=(9, 4), title="Persistent component with and without omitted dividends"
)
plt.show()
