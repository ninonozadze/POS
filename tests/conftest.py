from typing import Any, Generator

import pytest
from fastapi.testclient import TestClient

from app.__main__ import create_app


@pytest.fixture
def client() -> Generator[TestClient, Any, None]:
    # sqlite = Sqlite(":memory:")
    # app = setup(sqlite)
    app = create_app()
    with TestClient(app) as client:
        yield client