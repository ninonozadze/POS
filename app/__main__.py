from typing import Any, Dict

import uvicorn
from fastapi import FastAPI

from app.infra.dependencies import get_db_connection
from app.infra.repositories.product_repository import ProductRepository
from app.infra.repositories.receipt_repository import ReceiptRepository
from app.infra.repositories.shift_repository import ShiftRepository
from app.infra.repositories.transaction_repository import TransactionRepository
from app.presentation.receipt_endpoints import receipts_api
from app.service.product_service import ProductService
from app.service.receipt_service import ReceiptService
from app.service.shift_service import ShiftService
from app.service.transaction_service import TransactionService


def create_app() -> FastAPI:
    app = FastAPI()

    # Create connection factory
    conn_factory = get_db_connection()

    # Initialize repositories
    product_repo = ProductRepository(conn_factory)
    product_repo.create_table()

    shift_repo = ShiftRepository(conn_factory)
    shift_repo.create_table()

    receipt_repo = ReceiptRepository(conn_factory)
    receipt_repo.create_tables()

    product_service = ProductService(product_repo)
    shift_service = ShiftService(shift_repo)
    receipt_service = ReceiptService(receipt_repo, product_repo, shift_service)

    transaction_repo = TransactionRepository(conn_factory)
    transaction_repo.create_table()
    transaction_service = TransactionService(transaction_repo)

    services: Dict[str, Any] = {
        "product": product_service,
        "shift": shift_service,
        "receipt": receipt_service,
        "transaction": transaction_service,
    }
    app.state.services = services

    # Include routers
    from app.presentation.customer_endpoints import customer_api
    from app.presentation.product_endpoints import products_api
    from app.presentation.report_endpoints import reports_api
    from app.presentation.shift_endpoints import shifts_api

    app.include_router(products_api, prefix="/products")
    app.include_router(reports_api, prefix="/reports")
    app.include_router(customer_api, prefix="/customer")
    app.include_router(receipts_api, prefix="/receipts")
    app.include_router(shifts_api, prefix="/shifts")
    app.include_router(customer_api, prefix="/customer")

    return app


app = create_app()

if __name__ == "__main__":
    uvicorn.run("app.__main__:app", host="0.0.0.0", port=8000, reload=True)