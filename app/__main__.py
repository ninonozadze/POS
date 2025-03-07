from typing import Any, Dict

import uvicorn
from fastapi import FastAPI

from app.infra.dependencies import get_db_connection
from app.infra.external_services.rate_service import RateService
from app.infra.repositories.campaign_repository import CampaignRepository
from app.infra.repositories.product_repository import ProductRepository
from app.infra.repositories.receipt_repository import ReceiptRepository
from app.infra.repositories.shift_repository import ShiftRepository
from app.infra.repositories.transaction_repository import TransactionRepository
from app.presentation.campaign_endpoints import campaigns_api
from app.presentation.cashier_endpoints import cashier_api
from app.presentation.customer_endpoints import customer_api
from app.presentation.product_endpoints import products_api
from app.presentation.report_endpoints import reports_api
from app.service.campaign_service import CampaignService
from app.service.product_service import ProductService
from app.service.receipt_service import ReceiptService
from app.service.shift_service import ShiftService
from app.service.transaction_service import TransactionService


def create_app(db_name: str = "db.sqlite3") -> FastAPI:
    app = FastAPI()

    # Create connection factory
    conn_factory = get_db_connection(db_name)

    # Initialize repositories
    product_repo = ProductRepository(conn_factory)
    product_repo.create_table()

    shift_repo = ShiftRepository(conn_factory)
    shift_repo.create_table()

    receipt_repo = ReceiptRepository(conn_factory)
    receipt_repo.create_tables()

    product_service = ProductService(product_repo)
    shift_service = ShiftService(shift_repo,
                                 receipt_repo)
    receipt_service = ReceiptService(receipt_repo,
                                     product_repo, shift_service)

    transaction_repo = TransactionRepository(conn_factory)
    transaction_repo.create_table()
    transaction_service = TransactionService(transaction_repo)

    campaign_repo = CampaignRepository(conn_factory)
    campaign_repo.create_table()

    campaign_service = CampaignService(campaign_repo)

    rates_service = RateService()

    services: Dict[str, Any] = {
        "product": product_service,
        "shift": shift_service,
        "receipt": receipt_service,
        "transaction": transaction_service,
        "campaign": campaign_service,
        "rates": rates_service
    }
    app.state.services = services

    app.include_router(products_api, prefix="/products", tags=["Products"])
    app.include_router(cashier_api, prefix="/cashier", tags=["Cashiers"])
    app.include_router(customer_api, prefix="/customer", tags=["Customers"])

    app.include_router(reports_api, prefix="/reports", tags=["Reports"])
    app.include_router(campaigns_api, prefix="/campaigns", tags=["Campaigns"])

    return app


app = create_app()


@app.get("/")
def read_root():
    return {
        "message": "Welcome to the POS (Point of Sale) API",
        "version": "1.0.0",
        "docs_url": "/docs",
        "endpoints": {
            "products": "/products",
            "cashier": "/cashier",
            "campaigns": "/campaigns",
            "reports": "/reports"
        }
    }


if __name__ == "__main__":
    uvicorn.run("app.__main__:app", host="0.0.0.0", port=8000, reload=True)
