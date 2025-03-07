import sqlite3
from unittest.mock import MagicMock

import pytest
from fastapi import Request

from app.infra.dependencies import (
    get_campaign_service,
    get_db_connection,
    get_products_service,
    get_rates_service,
    get_receipt_service,
    get_shift_service,
    get_transaction_service,
)
from app.infra.external_services.rate_service import RateService
from app.service.campaign_service import CampaignService
from app.service.product_service import ProductService
from app.service.receipt_service import ReceiptService
from app.service.shift_service import ShiftService
from app.service.transaction_service import TransactionService


@pytest.fixture
def mock_request():
    return MagicMock(spec=Request)


@pytest.fixture
def mock_services(mock_request):
    mock_request.app.state.services = {
        "product": MagicMock(spec=ProductService),
        "receipt": MagicMock(spec=ReceiptService),
        "shift": MagicMock(spec=ShiftService),
        "transaction": MagicMock(spec=TransactionService),
        "campaign": MagicMock(spec=CampaignService),
        "rates": MagicMock(spec=RateService),
    }
    return mock_request


def test_get_products_service(mock_services):
    mock_request = mock_services
    product_service = get_products_service(mock_request)

    assert isinstance(product_service, ProductService)


def test_get_receipt_service(mock_services):
    mock_request = mock_services
    receipt_service = get_receipt_service(mock_request)

    assert isinstance(receipt_service, ReceiptService)


def test_get_shift_service(mock_services):
    mock_request = mock_services
    shift_service = get_shift_service(mock_request)

    assert isinstance(shift_service, ShiftService)


def test_get_transaction_service(mock_services):
    mock_request = mock_services
    transaction_service = get_transaction_service(mock_request)

    assert isinstance(transaction_service, TransactionService)


def test_get_campaign_service(mock_services):
    mock_request = mock_services
    campaign_service = get_campaign_service(mock_request)

    assert isinstance(campaign_service, CampaignService)


def test_get_rates_service(mock_services):
    mock_request = mock_services
    rates_service = get_rates_service(mock_request)

    assert isinstance(rates_service, RateService)


def test_get_db_connection():
    db_connection_callable = get_db_connection("test.db")
    conn = db_connection_callable()

    assert isinstance(conn, sqlite3.Connection)
    assert conn.row_factory == sqlite3.Row
