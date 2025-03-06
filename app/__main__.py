import sqlite3
from typing import Any, Dict

import uvicorn
from fastapi import FastAPI


def setup() -> FastAPI:
    app = FastAPI()

    conn = sqlite3.Connection("db.sqlite3")
    conn.row_factory = sqlite3.Row
    services: Dict[str, Any] = {}

    """ example
    repo = Repository(conn)
    service = Service(repo)
    services["product"] = service
    """

    """ in the endpoints dependency injection
    def products_service(request: Request) -> ProductService:
        return request.app.state.services["product"]
    """

    app.state.services = services
    return app


if __name__ == "__main__":
    uvicorn.run(setup(), host="0.0.0.0", port=8000)  # values could be taken out to .env
