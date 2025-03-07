import sqlite3
from typing import Callable

from fastapi import Request

from app.infra.external_services.rate_service import RateService
from app.service.campaign_service import CampaignService
from app.service.product_service import ProductService
from app.service.receipt_service import ReceiptService
from app.service.shift_service import ShiftService
from app.service.transaction_service import TransactionService


def get_db_connection(db_name: str) -> Callable[[], sqlite3.Connection]:
    def create_connection() -> sqlite3.Connection:
        conn = sqlite3.connect(db_name, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        return conn

    return create_connection


def get_products_service(request: Request) -> ProductService:
    service: ProductService = request.app.state.services["product"]
    return service

def get_receipt_service(request: Request) -> ReceiptService:
    service: ReceiptService = request.app.state.services["receipt"]
    return service

def get_shift_service(request: Request) -> ShiftService:
    service: ShiftService = request.app.state.services["shift"]
    return service

def get_transaction_service(request: Request) -> TransactionService:
    service: TransactionService = request.app.state.services["transaction"]
    return service


def get_campaign_service(request: Request) -> CampaignService:
    service: CampaignService = request.app.state.services["campaign"]
    return service

def get_rates_service(request: Request) -> RateService:
    service: RateService = request.app.state.services["rates"]
    return service