"""Run or update the project. This file uses the `doit` Python package. It works
like a Makefile, but is Python-based.

The pipeline, in order:

    pull -> tidy -> dividend growth -> persistent component -> regressions
                          |                    |
                          v                    v
                      omissions -> growth incl. omissions -> extension regressions
                                                                   |
    validation, figures, tables  <---------------------------------+
                          |
                          v
            notebook, LaTeX report, ChartBook site, tests

Every task lists the files it reads (`file_dep`) and writes (`targets`).
doit reruns a task only when one of its dependencies changed. Changing a
constant in `src/settings.py` (for example END_DATE) reruns everything,
because every task depends on that file.
"""

#######################################
## Configuration and Helpers for PyDoit
#######################################
## Make sure the src folder is in the path
import sys

sys.path.insert(1, "./src/")

import shutil
from os import environ
from pathlib import Path

from doit.tools import config_changed

from settings import END_DATE, PULL_START_DATE, config, use_synthetic_data

DOIT_CONFIG = {"backend": "sqlite3", "dep_file": "./.doit-db.sqlite"}


BASE_DIR = config("BASE_DIR")
DATA_DIR = config("DATA_DIR")
MANUAL_DATA_DIR = config("MANUAL_DATA_DIR")
OUTPUT_DIR = config("OUTPUT_DIR")
OS_TYPE = config("OS_TYPE")

## Helpers for handling Jupyter Notebook tasks
environ["PYDEVD_DISABLE_FILE_VALIDATION"] = "1"


# fmt: off
## Helper functions for automatic execution of Jupyter notebooks
def jupyter_execute_notebook(notebook_path):
    return f"jupyter nbconvert --execute --to notebook --ClearMetadataPreprocessor.enabled=True --inplace {notebook_path}"
def jupyter_to_html(notebook_path, output_dir=OUTPUT_DIR):
    return f"jupyter nbconvert --to html --output-dir={output_dir} {notebook_path}"
def jupyter_to_md(notebook_path, output_dir=OUTPUT_DIR):
    """Requires jupytext"""
    return f"jupytext --to markdown --output-dir={output_dir} {notebook_path}"
def jupyter_clear_output(notebook_path):
    """Clear the output of a notebook"""
    return f"jupyter nbconvert --ClearOutputPreprocessor.enabled=True --ClearMetadataPreprocessor.enabled=True --inplace {notebook_path}"
# fmt: on


def mv(from_path, to_path):
    """Move a file to a folder"""
    from_path = Path(from_path)
    to_path = Path(to_path)
    to_path.mkdir(parents=True, exist_ok=True)
    if OS_TYPE == "nix":
        command = f"mv {from_path} {to_path}"
    else:
        command = f"move {from_path} {to_path}"
    return command


def copy_file(origin_path, destination_path, mkdir=True):
    """Create a Python action for copying a file."""

    def _copy_file():
        origin = Path(origin_path)
        dest = Path(destination_path)
        if mkdir:
            dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(origin, dest)

    return _copy_file


##################################
## Begin rest of PyDoit tasks here
##################################

SRC = Path("./src")
SETTINGS = SRC / "settings.py"


def data(*names):
    """Paths in DATA_DIR."""
    return [DATA_DIR / name for name in names]


def output(*names):
    """Paths in OUTPUT_DIR."""
    return [OUTPUT_DIR / name for name in names]


def script_task(script, file_dep, targets, doc):
    """A task that runs one script in src/ and declares what it reads and writes."""
    return {
        "doc": doc,
        "actions": [f"python ./src/{script}"],
        "file_dep": [SETTINGS, SRC / script, *file_dep],
        "targets": targets,
        "clean": True,
        "verbosity": 2,
    }


RAW_CRSP = data(
    "crsp_dsedist.parquet",
    "crsp_dsedist_undated.parquet",
    "crsp_dsenames.parquet",
    "crsp_dsedelist.parquet",
    "crsp_dsi.parquet",
)
RAW_FRED = data("fred_macro.parquet")
EVENTS = data(
    "clean_dividend_events.parquet",
    "clean_dividend_declarations.parquet",
    "clean_dividend_ex_dates.parquet",
    "dividend_filter_counts.parquet",
)
MACRO = data("clean_macro_quarterly.parquet")
GROWTH = data(
    "matched_dividend_events.parquet",
    "daily_dividend_growth_calendar.parquet",
    "daily_dividend_growth.parquet",
    "crsp_topdown_daily.parquet",
)
STATES = data("persistent_component.parquet", "persistent_component_params.parquet")
REGRESSIONS = data("regression_results.parquet")
OMISSIONS = data(
    "dividend_expectations.parquet",
    "omission_events.parquet",
    "initiation_events.parquet",
    "extensive_margin_index_quarterly.parquet",
    "suspension_counts_annual.parquet",
)
EXTENSIVE = data(
    "daily_dividend_growth_extensive.parquet",
    "persistent_component_extensive.parquet",
    "persistent_component_extensive_params.parquet",
)
EXT_REGRESSIONS = data(
    "extension_regression_results.parquet",
    "extension_oos_results.parquet",
    "extension_scorecard.parquet",
    "extension_oos_forecasts.parquet",
    "extension_oos_robustness.parquet",
)
VALIDATION = data(
    "validation_checks.parquet",
    "validation_annual_reconciliation.parquet",
    "validation_annual_coverage.parquet",
    "validation_quick_resumption.parquet",
)
VALIDATION_FIGURE = output("figure_validation.png")
FIGURES = output(
    "figure1_announcements_2014q2.png",
    "figure2_bottom_up_vs_top_down.png",
    "figure3_persistent_component.png",
    "figure_update_persistent_component.png",
    "figure_omission_index.png",
    "figure_suspension_counts.png",
    "figure_mu_with_omissions.png",
    "chart_daily_dividend_growth.html",
    "chart_persistent_component.html",
    "chart_omission_index.html",
)
TABLES = output(
    "table_filter_counts.tex",
    "table_state_space_params.tex",
    "table2_panel_a.tex",
    "table4_panel_a.tex",
    "table_validation.tex",
    "table_extension_regressions.tex",
    "table_extension_oos.tex",
    "table_extension_oos_robustness.tex",
    "table_extension_scorecard.tex",
    "table_suspension_counts.tex",
    "table_suspension_hand_check.tex",
    "report_numbers.tex",
)


def task_config():
    """Create empty directories for data and output if they don't exist"""
    return {
        "actions": ["python ./src/settings.py"],
        "targets": [DATA_DIR, OUTPUT_DIR],
        "file_dep": ["./src/settings.py"],
        "clean": [],
    }


def task_pull():
    """Pull raw data from WRDS and FRED (or simulate it if USE_SYNTHETIC_DATA=1)

    Pulls do not depend on settings.py as a whole: they rerun only when the
    pull script, the sample dates or the data source change. Changing any other
    constant in settings.py reruns the analysis without downloading again.
    """
    pull_config = config_changed(
        {
            "PULL_START_DATE": str(PULL_START_DATE),
            "END_DATE": str(END_DATE),
            "USE_SYNTHETIC_DATA": use_synthetic_data(),
        }
    )
    simulator = [SRC / "synthetic_data.py"] if use_synthetic_data() else []
    for name, script, targets, doc in [
        (
            "crsp",
            "pull_crsp.py",
            RAW_CRSP + data("data_source.txt"),
            "CRSP distributions, names, delistings and the daily index",
        ),
        (
            "fred",
            "pull_fred.py",
            RAW_FRED,
            "GDP, consumption and price indexes from FRED",
        ),
    ]:
        yield {
            "name": name,
            "doc": doc,
            "actions": [f"python ./src/{script}"],
            "file_dep": [SRC / script, *simulator],
            "uptodate": [pull_config],
            "targets": targets,
            "task_dep": ["config"],
            "clean": [],  # do not delete downloaded data with `doit clean`
            "verbosity": 2,
        }


def task_tidy():
    """Turn the raw pulls into tidy tables. No analysis happens here."""
    yield {
        "name": "dividends",
        **script_task(
            "clean_dividends.py",
            [SRC / "pull_crsp.py", *RAW_CRSP],
            EVENTS,
            "One row per firm and declaration date",
        ),
    }
    yield {
        "name": "macro",
        **script_task(
            "clean_macro.py",
            [SRC / "pull_fred.py", *RAW_FRED],
            MACRO,
            "Quarterly real GDP and real consumption",
        ),
    }


def task_dividend_growth():
    """Year-over-year matching, daily bottom-up growth and the top-down benchmark"""
    return script_task(
        "calc_dividend_growth.py",
        [SRC / "clean_dividends.py", *EVENTS, *RAW_CRSP],
        GROWTH,
        task_dividend_growth.__doc__,
    )


def task_persistent_component():
    """Estimate the state-space models and extract the persistent component"""
    return script_task(
        "calc_persistent_component.py",
        [SRC / "calc_dividend_growth.py", *GROWTH],
        STATES,
        task_persistent_component.__doc__,
    )


def task_regressions():
    """Table II Panel A and Table IV Panel A"""
    return script_task(
        "calc_predictive_regressions.py",
        [SRC / "calc_persistent_component.py", *STATES, *GROWTH, *MACRO],
        REGRESSIONS,
        task_regressions.__doc__,
    )


def task_omissions():
    """Extension: infer omissions and initiations from CRSP"""
    return script_task(
        "calc_omissions.py",
        [SRC / "calc_dividend_growth.py", *GROWTH, *EVENTS, *RAW_CRSP],
        OMISSIONS,
        task_omissions.__doc__,
    )


def task_extensive_growth():
    """Extension: growth and persistent component including omitted dividends"""
    return script_task(
        "calc_extensive_growth.py",
        [
            SRC / "calc_omissions.py",
            SRC / "calc_persistent_component.py",
            *GROWTH,
            *OMISSIONS,
        ],
        EXTENSIVE,
        task_extensive_growth.__doc__,
    )


def task_extension_regressions():
    """Extension: do omissions add predictive power? In and out of sample"""
    return script_task(
        "calc_extension_regressions.py",
        [
            SRC / "calc_predictive_regressions.py",
            SRC / "calc_extensive_growth.py",
            *STATES,
            *EXTENSIVE,
            *OMISSIONS,
            *GROWTH,
            *MACRO,
        ],
        EXT_REGRESSIONS,
        task_extension_regressions.__doc__,
    )


def task_validate():
    """Check the data against independent sources and the published papers"""
    return script_task(
        "validate_data.py",
        [
            SRC / "paper_values.py",
            SRC / "calc_omissions.py",
            Path("./data_manual/suspension_hand_check.csv"),
            *RAW_CRSP,
            *EVENTS,
            *GROWTH,
            *OMISSIONS,
        ],
        VALIDATION + VALIDATION_FIGURE,
        task_validate.__doc__,
    )


def task_figures():
    """Draw the figures of the report and the interactive charts of the site"""
    return script_task(
        "plot_figures.py",
        [SRC / "paper_values.py", *GROWTH, *STATES, *EXTENSIVE, *OMISSIONS],
        FIGURES,
        task_figures.__doc__,
    )


def task_tables():
    """Write every LaTeX table and every number quoted in the report"""
    return script_task(
        "make_report_tables.py",
        [
            SRC / "paper_values.py",
            Path("./data_manual/suspension_hand_check.csv"),
            *data("crsp_dsedist_undated.parquet"),
            *EVENTS,
            *GROWTH,
            *STATES,
            *REGRESSIONS,
            *OMISSIONS,
            *EXTENSIVE,
            *EXT_REGRESSIONS,
            *VALIDATION,
        ],
        TABLES,
        task_tables.__doc__,
    )


notebook_tasks = {
    "01_tour_of_the_data.ipynb.py": {
        "path": "./src/01_tour_of_the_data.ipynb.py",
        "file_dep": [*EVENTS, *GROWTH, *STATES, *REGRESSIONS, *OMISSIONS, *EXTENSIVE],
        "targets": [],
    },
}


# fmt: off
def task_run_notebooks():
    """Preps the notebooks for presentation format.
    Execute notebooks if the script version of it has been changed.
    """
    for notebook in notebook_tasks:
        pyfile_path = Path(notebook_tasks[notebook]["path"])
        notebook_path = pyfile_path.with_suffix("")  # strips .py, leaves .ipynb
        notebook_name = notebook_path.stem  # e.g. "01_tour_of_the_data"
        yield {
            "name": notebook,
            "actions": [
                f"jupytext --to notebook --output {notebook_path} {pyfile_path}",
                jupyter_execute_notebook(notebook_path),
                jupyter_to_html(notebook_path),
                mv(notebook_path, OUTPUT_DIR),
            ],
            "file_dep": [
                pyfile_path,
                *notebook_tasks[notebook]["file_dep"],
            ],
            "targets": [
                OUTPUT_DIR / f"{notebook_name}.html",
                OUTPUT_DIR / f"{notebook_name}.ipynb",
                *notebook_tasks[notebook]["targets"],
            ],
            "clean": True,
        }
# fmt: on


def task_compile_latex_docs():
    """Compile the LaTeX report to PDF"""
    return {
        "actions": [
            "latexmk -xelatex -halt-on-error -cd ./reports/replication_report.tex",
            "latexmk -xelatex -halt-on-error -c -cd ./reports/replication_report.tex",
        ],
        "targets": ["./reports/replication_report.pdf"],
        "file_dep": [
            "./reports/replication_report.tex",
            "./reports/bibliography.bib",
            *TABLES,
            *VALIDATION_FIGURE,
            *[f for f in FIGURES if f.suffix == ".png"],
        ],
        "clean": True,
    }


def task_build_chartbook_site():
    """Build the ChartBook site into ./docs"""
    notebook_scripts = [
        Path(notebook_tasks[notebook]["path"]) for notebook in notebook_tasks
    ]
    return {
        "actions": ["chartbook docs build -f"],
        "targets": ["./docs/index.html"],
        "file_dep": [
            "./README.md",
            "./chartbook.toml",
            *notebook_scripts,
            *[f for f in FIGURES if f.suffix == ".html"],
        ],
        "task_dep": ["run_notebooks"],
        "clean": True,
    }


def task_run_pytest():
    """Run the unit, replication and validation tests"""
    test_output = OUTPUT_DIR / "pytest_results.xml"

    def run_pytest():
        import subprocess

        result = subprocess.run(["pytest", f"--junitxml={test_output}"], check=False)
        if result.returncode != 0:
            # Remove the XML so doit won't consider the target up-to-date
            Path(test_output).unlink(missing_ok=True)
            raise RuntimeError(f"pytest failed with exit code {result.returncode}")

    return {
        "actions": [run_pytest],
        "targets": [test_output],
        "file_dep": [*SRC.glob("*.py"), *VALIDATION, *REGRESSIONS, *STATES],
        "clean": True,
        "verbosity": 2,
    }
