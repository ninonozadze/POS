from typing import Any, Generator

import pytest
from fastapi.testclient import TestClient

from app.__main__ import setup


@pytest.fixture
def client() -> Generator[TestClient, Any, None]:
    # sqlite = Sqlite(":memory:")
    # app = setup(sqlite)
    app = setup()
    with TestClient(app) as client:
        yield client