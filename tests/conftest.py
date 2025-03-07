from typing import Any, Generator

import pytest
from fastapi.testclient import TestClient

from app.__main__ import create_app


@pytest.fixture
def client() -> Generator[TestClient, Any, None]:
    app = create_app("db.sqlite3")
    with TestClient(app) as client:
        yield client