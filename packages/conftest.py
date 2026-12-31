"""Shared fixture paths for the workspace test suite."""

from pathlib import Path

import pytest

FIXTURES = Path(__file__).resolve().parent / "poi-core" / "tests" / "fixtures"
FIXTURE_SERVER_NAME = "91E3E5D969F86844BDFB8BFC950A350E"


@pytest.fixture(scope="session")
def fixture_saves_root() -> Path:
    return FIXTURES / "SavesLocal"


@pytest.fixture(scope="session")
def fixture_server() -> Path:
    return FIXTURES / "SavesLocal" / FIXTURE_SERVER_NAME


@pytest.fixture(scope="session")
def fixture_localization() -> Path:
    return FIXTURES / "Localization.csv"
