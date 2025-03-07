from uuid import uuid4

import pytest
from pydantic import ValidationError

from app.domain.dto.report_dto import (
    ItemQuantity,
    RevenueByCurrency,
    SalesReportResponse,
    ShiftReportResponse,
)


def test_revenue_by_currency_initialization():
    data = {"GEL": 100.0, "USD": 50.0, "EUR": 30.0}
    revenue = RevenueByCurrency.from_dict(data)

    assert revenue.GEL == 100.0
    assert revenue.USD == 50.0
    assert revenue.EUR == 30.0


def test_revenue_by_currency_missing_currency():
    data = {"GEL": 100.0, "USD": 50.0}
    revenue = RevenueByCurrency.from_dict(data)

    assert revenue.GEL == 100.0
    assert revenue.USD == 50.0
    assert revenue.EUR == 0.0


def test_item_quantity_initialization():
    item_data = {"item_id": "item123", "quantity": 10}
    item = ItemQuantity(**item_data)

    assert item.item_id == "item123"
    assert item.quantity == 10


def test_shift_report_response_initialization():
    shift_data = {
        "shift_id": str(uuid4()),
        "status": "completed",
        "n_receipts": 100,
        "items": {"item123": 10, "item456": 5},
        "revenue": {"GEL": 100.0, "USD": 50.0, "EUR": 30.0}
    }
    shift_report = ShiftReportResponse.from_dict(shift_data)

    assert shift_report.shift_id
    assert shift_report.status == "completed"
    assert shift_report.n_receipts == 100
    assert len(shift_report.items) == 2
    assert shift_report.items[0].item_id == "item123"
    assert shift_report.items[0].quantity == 10
    assert shift_report.revenue.GEL == 100.0
    assert shift_report.revenue.USD == 50.0
    assert shift_report.revenue.EUR == 30.0


def test_shift_report_response_missing_data():
    shift_data = {
        "shift_id": str(uuid4()),
        "status": "completed",
        "n_receipts": 100,
        "items": {"item123": 10},
        "revenue": {"GEL": 100.0}
    }
    shift_report = ShiftReportResponse.from_dict(shift_data)
    assert shift_report.revenue.USD == 0.0
    assert shift_report.revenue.EUR == 0.0


def test_sales_report_response_initialization():
    sales_data = {
        "n_shifts": 10,
        "n_receipts": 100,
        "revenue": {"GEL": 1000.0, "USD": 500.0, "EUR": 300.0}
    }
    sales_report = SalesReportResponse(**sales_data)

    assert sales_report.n_shifts == 10
    assert sales_report.n_receipts == 100
    assert sales_report.revenue.GEL == 1000.0
    assert sales_report.revenue.USD == 500.0
    assert sales_report.revenue.EUR == 300.0


def test_invalid_shift_report_response():
    shift_data = {
        "shift_id": str(uuid4()),
        "status": "completed",
        "n_receipts": "invalid",
        "items": {"item123": 10},
        "revenue": {"GEL": 100.0, "USD": 50.0}
    }
    with pytest.raises(ValidationError):
        ShiftReportResponse.from_dict(shift_data)
