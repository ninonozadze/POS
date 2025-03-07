import sqlite3
from typing import Any, Dict, Generator

import uvicorn
from fastapi import FastAPI

from app.infra.repositories.product_repository import ProductRepository
from app.infra.repositories.receipt_repository import ReceiptRepository
from app.infra.repositories.shift_repository import ShiftRepository
from app.presentation.customer_endpoints import customer_api
from app.presentation.product_endpoints import products_api
from app.presentation.report_endpoints import reports_api
from app.service.product_service import ProductService
from app.service.receipt_service import ReceiptService
from app.service.shift_service import ShiftService


def get_db() -> Generator[sqlite3.Connection, None, None]:
    conn = sqlite3.connect("db.sqlite3")
    conn.row_factory = sqlite3.Row
    yield conn


def setup() -> FastAPI:
    app = FastAPI()

    services: Dict[str, Any] = {}
    conn = next(get_db())

    product_repo = ProductRepository(conn)
    product_repo.create_table()
    product_service = ProductService(product_repo)

    shift_repo = ShiftRepository(conn)
    shift_repo.create_table()
    shift_service = ShiftService(shift_repo)

    receipt_repo = ReceiptRepository(conn)
    receipt_repo.create_tables()
    receipt_service = ReceiptService(receipt_repo, product_repo, shift_service)

    services["product"] = product_service
    services["shift"] = shift_service
    services["receipt"] = receipt_service

    app.state.services = services

    app.include_router(products_api, prefix="/products")
    app.include_router(reports_api, prefix="/reports")
    app.include_router(customer_api, prefix="/customer")

    return app


if __name__ == "__main__":
    uvicorn.run(setup(), host="0.0.0.0", port=8000)  # values could be taken out to .env
