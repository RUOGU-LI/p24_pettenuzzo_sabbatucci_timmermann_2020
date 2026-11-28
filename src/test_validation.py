"""Stop the build when a data validation check fails.

validate_data.py records every check in a table (and the report prints it).
This test turns each applicable check into an assertion. Checks against the
published papers are only applicable to real CRSP data; on synthetic data
they are skipped.
"""

from pathlib import Path

import pytest

import validate_data
from settings import config

DATA_DIR = Path(config("DATA_DIR"))
CHECKS_PATH = DATA_DIR / validate_data.CHECKS_FILE


def _load_checks():
    """Rows of the validation table, or an empty list before the pipeline has run."""
    if not CHECKS_PATH.exists():
        return []
    return validate_data.load_checks(DATA_DIR).to_dict("records")


CHECKS = _load_checks()


@pytest.mark.skipif(
    not CHECKS, reason="Run `doit` first to build the validation table."
)
@pytest.mark.parametrize("check", CHECKS, ids=[c["check"] for c in CHECKS])
def test_validation_check(check):
    """Each applicable validation check must pass within its preset tolerance."""
    if not check["applicable"]:
        pytest.skip("Needs real CRSP data.")
    assert check["passed"], (
        f"{check['check']}: value {check['value']:.6g}, benchmark "
        f"{check['benchmark']:.6g}, tolerance {check['tolerance']}"
    )
