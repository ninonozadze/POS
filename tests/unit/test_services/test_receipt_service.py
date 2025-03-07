from unittest.mock import MagicMock
from uuid import uuid4

import pytest

from app.domain.shared.currency import Currency
from app.service.receipt_service import ReceiptService


@pytest.fixture
def mock_receipt_repository():
    return MagicMock()


@pytest.fixture
def mock_product_repository():
    return MagicMock()


@pytest.fixture
def mock_shift_service():
    return MagicMock()


@pytest.fixture
def receipt_service(mock_receipt_repository,
                    mock_product_repository,
                    mock_shift_service):
    return ReceiptService(
        receipt_repository=mock_receipt_repository,
        product_repository=mock_product_repository,
        shift_service=mock_shift_service
    )

def test_add_item_to_closed_receipt(receipt_service,
                                    mock_receipt_repository):
    receipt_id = uuid4()
    product_id = uuid4()
    quantity = 2

    # Mock receipt as closed
    mock_receipt = MagicMock()
    mock_receipt.is_closed = True
    mock_receipt_repository.get_receipt.return_value = mock_receipt

    # Call method and assert ValueError is raised
    with pytest.raises(ValueError):
        receipt_service.add_item_to_receipt(receipt_id, product_id, quantity)


def test_close_receipt(receipt_service,
                       mock_receipt_repository):
    receipt_id = uuid4()

    # Mock receipt
    mock_receipt = MagicMock(is_closed=False)
    mock_receipt_repository.get_receipt.return_value = mock_receipt

    # Call method
    receipt = receipt_service.close_receipt(receipt_id, Currency.GEL)

    # Assert repository update is called
    mock_receipt_repository.update_receipt.assert_called_once_with(mock_receipt)
    assert receipt is mock_receipt


def test_apply_discount(receipt_service, mock_receipt_repository):
    receipt_id = uuid4()
    discount_amount = 5.0

    # Mock receipt
    mock_receipt = MagicMock(is_closed=False, total_price=100.0)
    mock_receipt_repository.get_receipt.return_value = mock_receipt

    # Call method
    receipt = receipt_service.apply_discount(receipt_id, discount_amount)

    # Assert repository update is called
    mock_receipt_repository.update_receipt.assert_called_once_with(mock_receipt)
    assert receipt is mock_receipt


def test_apply_item_discount(receipt_service, mock_receipt_repository):
    receipt_id = uuid4()
    item_id = uuid4()
    discount_amount = 5.0

    # Mock receipt
    mock_receipt = MagicMock(is_closed=False,
                             items=[MagicMock(id=item_id, total_price=10.0)])
    mock_receipt_repository.get_receipt.return_value = mock_receipt

    # Call method
    receipt = receipt_service.apply_item_discount(receipt_id, item_id, discount_amount)

    # Assert repository update is called
    mock_receipt_repository.update_receipt.assert_called_once_with(mock_receipt)
    assert receipt is mock_receipt


def test_cancel_receipt(receipt_service, mock_receipt_repository):
    receipt_id = uuid4()

    # Mock receipt
    mock_receipt = MagicMock(is_closed=False)
    mock_receipt_repository.get_receipt.return_value = mock_receipt

    # Call method
    receipt_service.cancel_receipt(receipt_id)

    # Assert delete method was called
    mock_receipt_repository.delete_receipt.assert_called_once_with(receipt_id)


def test_remove_item_from_receipt(receipt_service, mock_receipt_repository):
    receipt_id = uuid4()
    item_id = uuid4()

    # Mock receipt
    mock_receipt = MagicMock(is_closed=False, items=[MagicMock(id=item_id)])
    mock_receipt_repository.get_receipt.return_value = mock_receipt

    # Call method
    receipt = receipt_service.remove_item(receipt_id, item_id)

    # Assert repository update is called
    mock_receipt_repository.update_receipt.assert_called_once_with(mock_receipt)
    assert receipt is mock_receipt
