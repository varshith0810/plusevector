import os
import pytest

API_BASE = os.environ.get("TEST_API_BASE", "http://localhost:8001")


@pytest.fixture(scope="session")
def api_base():
    return API_BASE
