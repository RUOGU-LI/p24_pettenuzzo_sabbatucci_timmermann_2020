"""Draw every figure of the report and the interactive charts of the site.

Static PNG files go into the LaTeX report. Interactive HTML files (Plotly)
are registered as charts in chartbook.toml.

Replication
-----------
figure1_announcements_2014q2   Figure 1 of the paper
figure2_bottom_up_vs_top_down  Figure 2 of the paper
figure3_persistent_component   Figure 3 of the paper

Update
------
figure_update_persistent_component   Figure 3 extended to END_DATE

Extension
---------
figure_omission_index          quarterly omission and initiation shares
figure_suspension_counts       inferred suspending firms per year against the
                               hand-collected counts of the 2023 paper
figure_mu_with_omissions       persistent component with and without omissions
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import plotly.graph_objects as go

import calc_dividend_growth
import calc_extensive_growth
import calc_omissions
import calc_persistent_component
import paper_values
from settings import PAPER_END_DATE, START_DATE, config

DATA_DIR = Path(config("DATA_DIR"))
OUTPUT_DIR = Path(config("OUTPUT_DIR"))

BLUE = "#1f4e79"
ORANGE = "#c55a11"
GREY = "#7f7f7f"

plt.rcParams.update(
    {
        "figure.dpi": 150,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "grid.alpha": 0.3,
        "font.size": 9,
    }
)


def _save(fig, name):
    """Save a matplotlib figure to OUTPUT_DIR as PNG."""
    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / f"{name}.png", bbox_inches="tight")
    plt.close(fig)


def plot_figure1(calendar_daily, start="2014-04-01", end="2014-06-30"):
    """Figure 1: matched announcers, their dollars and growth, 2014Q2, by calendar day.

    As in the paper, only firms with an announcement one year earlier are
    counted: those are the firms that enter the growth rate.
    """
    df = calendar_daily[
        (calendar_daily["date"] >= start) & (calendar_daily["date"] <= end)
    ]
    fig, axes = plt.subplots(3, 1, figsize=(7, 7), sharex=True)
    axes[0].bar(df["date"], df["n_matched"], color=BLUE, width=0.8)
    axes[0].set_ylabel("Firms announcing")
    axes[1].bar(df["date"], df["dollars"] / 1e9, color=BLUE, width=0.8)
    axes[1].set_ylabel("Dividends announced ($ billion)")
    axes[2].bar(df["date"], df["gross_growth"] - 1.0, color=BLUE, width=0.8)
    axes[2].axhline(0, color="black", linewidth=0.6)
    axes[2].set_ylabel("Year-over-year growth")
    axes[0].set_title("Dividend announcements in 2014Q2")
    _save(fig, "figure1_announcements_2014q2")


def plot_figure2(daily, topdown, end_date=PAPER_END_DATE):
    """Figure 2: bottom-up daily growth against the top-down CRSP measure."""
    bottom = daily[(daily["date"] >= START_DATE) & (daily["date"] <= end_date)]
    top = topdown[(topdown["date"] >= START_DATE) & (topdown["date"] <= end_date)]
    fig, axes = plt.subplots(2, 1, figsize=(7, 6), sharex=True)
    axes[0].plot(bottom["date"], bottom["log_growth"], color=BLUE, linewidth=0.4)
    axes[0].set_title("Bottom-up: log growth of dividends announced each day")
    axes[1].plot(top["date"], top["log_growth_yoy"], color=GREY, linewidth=0.4)
    axes[1].set_title("Top-down: log growth of dividends implied by the CRSP index")
    for ax in axes:
        ax.set_ylabel("Log growth, year over year")
    _save(fig, "figure2_bottom_up_vs_top_down")


def plot_figure3(states, sample="paper", name="figure3_persistent_component"):
    """Figure 3: persistent component without (top) and with (bottom) robustness."""
    nojump = calc_persistent_component.select_state(
        states, "nojump", sample, "smoothed"
    )
    robust = calc_persistent_component.select_state(
        states, "robust", sample, "smoothed"
    )
    fig, axes = plt.subplots(2, 1, figsize=(7, 6), sharex=True)
    axes[0].plot(nojump.index, nojump, color=GREY, linewidth=0.7)
    axes[0].set_title("Gaussian model without jumps")
    axes[1].plot(robust.index, robust, color=BLUE, linewidth=0.9)
    axes[1].set_title("Outlier-robust filter")
    for ax in axes:
        ax.axhline(0, color="black", linewidth=0.6)
        ax.set_ylabel("Persistent growth component")
    _save(fig, name)


def plot_update(states):
    """Persistent component through END_DATE, with the paper's sample end marked."""
    robust = calc_persistent_component.select_state(
        states, "robust", "update", "smoothed"
    )
    fig, ax = plt.subplots(figsize=(7, 3.5))
    ax.plot(robust.index, robust, color=BLUE, linewidth=0.9)
    ax.axvline(pd.Timestamp(PAPER_END_DATE), color=ORANGE, linestyle="--", linewidth=1)
    ax.text(
        pd.Timestamp(PAPER_END_DATE),
        ax.get_ylim()[1],
        " end of the paper's sample",
        color=ORANGE,
        va="top",
        fontsize=8,
    )
    ax.axhline(0, color="black", linewidth=0.6)
    ax.set_ylabel("Persistent growth component")
    ax.set_title("Persistent component of dividend growth, updated sample")
    _save(fig, "figure_update_persistent_component")


def plot_omission_index(index):
    """Quarterly omission share (count and dollar weighted) and initiation share."""
    df = index[index["date"] >= START_DATE]
    fig, axes = plt.subplots(2, 1, figsize=(7, 6), sharex=True)
    axes[0].plot(df["date"], 100 * df["omission_share"], color=BLUE, label="By count")
    axes[0].plot(
        df["date"],
        100 * df["omission_share_dollar"],
        color=ORANGE,
        label="Dollar weighted",
    )
    axes[0].set_ylabel("Percent of expected dividends")
    axes[0].set_title("Omitted dividends as a share of expected dividends")
    axes[0].legend(frameon=False)
    axes[1].plot(df["date"], 100 * df["initiation_share"], color=BLUE)
    axes[1].set_ylabel("Percent of announcements")
    axes[1].set_title("Initiations as a share of announcements")
    _save(fig, "figure_omission_index")


def plot_suspension_counts(annual):
    """Inferred suspending firms per year against hand-collected counts."""
    df = annual[annual["year"] >= START_DATE.year]
    published = paper_values.PST2023_SUSPENDERS
    fig, ax = plt.subplots(figsize=(7, 3.5))
    ax.bar(df["year"], df["n_suspending_firms"], color=BLUE, label="Inferred from CRSP")
    points = {
        2008: published["2008"],
        2009: published["2009"],
        2020: published["2020_jan_to_sep"],
    }
    ax.scatter(
        list(points),
        list(points.values()),
        color=ORANGE,
        zorder=3,
        label="Hand-collected (Pettenuzzo et al., 2023)",
    )
    ax.set_ylabel("Firms starting a suspension")
    ax.set_title("Firms that stop paying a dividend, by year")
    ax.legend(frameon=False)
    _save(fig, "figure_suspension_counts")


def plot_mu_with_omissions(states, states_ext, start="2005-01-01"):
    """Persistent component with and without omitted dividends."""
    base = calc_persistent_component.select_state(
        states, "robust", "update", "smoothed"
    )
    fig, ax = plt.subplots(figsize=(7, 3.8))
    ax.plot(base[start:].index, base[start:], color=GREY, label="Paper's measure")
    labels = {
        "realtime": "With omissions (real-time dating)",
        "expost": "With omissions (expected-date dating)",
    }
    colors = {"realtime": BLUE, "expost": ORANGE}
    for dating, label in labels.items():
        sub = states_ext[states_ext["dating"] == dating]
        ext = calc_persistent_component.select_state(
            sub, "robust", "update", "smoothed"
        )
        ax.plot(ext[start:].index, ext[start:], color=colors[dating], label=label)
    ax.axhline(0, color="black", linewidth=0.6)
    ax.set_ylabel("Persistent growth component")
    ax.set_title("Persistent component with and without omitted dividends")
    ax.legend(frameon=False, fontsize=8)
    _save(fig, "figure_mu_with_omissions")


def _line_chart(traces, title, yaxis_title, name):
    """Write an interactive Plotly line chart to OUTPUT_DIR."""
    fig = go.Figure()
    for label, series in traces.items():
        fig.add_trace(
            go.Scatter(x=series.index, y=series.values, name=label, mode="lines")
        )
    fig.update_layout(
        title=title,
        yaxis_title=yaxis_title,
        template="plotly_white",
        legend={"orientation": "h", "y": -0.15},
    )
    fig.write_html(OUTPUT_DIR / f"{name}.html", include_plotlyjs="cdn")


def write_interactive_charts(daily, states, states_ext, index):
    """Write the three interactive charts registered in chartbook.toml."""
    growth = daily[daily["date"] >= START_DATE].set_index("date")["log_growth"].dropna()
    _line_chart(
        {"Daily log growth": growth},
        "Daily bottom-up dividend growth",
        "Log growth, year over year",
        "chart_daily_dividend_growth",
    )
    base = calc_persistent_component.select_state(
        states, "robust", "update", "smoothed"
    )
    ext = calc_persistent_component.select_state(
        states_ext[states_ext["dating"] == "realtime"], "robust", "update", "smoothed"
    )
    _line_chart(
        {"Paper's measure": base, "Including omitted dividends": ext},
        "Persistent component of dividend growth",
        "Persistent growth component",
        "chart_persistent_component",
    )
    idx = index[index["date"] >= START_DATE].set_index("date")
    _line_chart(
        {
            "Omission share (count)": 100 * idx["omission_share"],
            "Omission share (dollar weighted)": 100 * idx["omission_share_dollar"],
        },
        "Omitted dividends as a share of expected dividends",
        "Percent",
        "chart_omission_index",
    )


if __name__ == "__main__":
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    daily = calc_dividend_growth.load_daily_growth(DATA_DIR)
    calendar_daily = calc_dividend_growth.load_daily_growth_calendar(DATA_DIR)
    topdown = calc_dividend_growth.load_topdown_daily(DATA_DIR)
    states = calc_persistent_component.load_states(DATA_DIR)
    states_ext = calc_extensive_growth.load_states_extensive(DATA_DIR)
    index = calc_omissions.load_quarterly_index(DATA_DIR)
    annual = calc_omissions.load_annual_counts(DATA_DIR)

    plot_figure1(calendar_daily)
    plot_figure2(daily, topdown)
    plot_figure3(states)
    plot_update(states)
    plot_omission_index(index)
    plot_suspension_counts(annual)
    plot_mu_with_omissions(states, states_ext)
    write_interactive_charts(daily, states, states_ext, index)
    print(f"Figures written to {OUTPUT_DIR}")
