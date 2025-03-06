from typing import Optional, List
from uuid import UUID

from app.domain.models.receipt import Receipt, ReceiptItem
from app.domain.shared.currency import Currency
from app.infra.repositories.product_repository import ProductRepository
from app.infra.repositories.receipt_repository import ReceiptRepository
from app.service.shift_service import ShiftService


class ReceiptService:
    def __init__(
            self,
            receipt_repository: ReceiptRepository,
            product_repository: ProductRepository,
            shift_service: ShiftService
    ):
        self.receipt_repository = receipt_repository
        self.product_repository = product_repository
        self.shift_service = shift_service

    def create_receipt(self,
                       cashier_id: UUID,
                       customer_id: Optional[UUID] = None) \
            -> Receipt:
        shift = self.shift_service.get_open_shift_by_cashier(cashier_id)
        if not shift:
            raise ValueError(f"Cashier {cashier_id} has no open shift")

        receipt = Receipt.create(cashier_id, shift.id, customer_id)
        self.receipt_repository.create_receipt(receipt)

        return receipt

    def add_item_to_receipt(self,
                            receipt_id: UUID,
                            product_id: UUID,
                            quantity: int) \
            -> Receipt:
        receipt = self.receipt_repository.get_receipt(receipt_id)
        if not receipt:
            raise ValueError(f"Receipt {receipt_id} not found")

        if receipt.is_closed:
            raise ValueError("Cannot add items to a closed receipt")

        product = self.product_repository.get_product(product_id)
        if not product:
            raise ValueError(f"Product {product_id} not found")

        item = ReceiptItem.create(
            receipt_id=receipt_id,
            product_id=product_id,
            quantity=quantity,
            unit_price=float(product.price)
        )

        self.receipt_repository.add_receipt_item(item)

        receipt.add_item(item)
        self.receipt_repository.update_receipt(receipt)

        return receipt

    def close_receipt(self,
                      receipt_id: UUID,
                      currency: Currency = Currency.GEL) \
            -> Receipt:
        receipt = self.receipt_repository.get_receipt(receipt_id)
        if not receipt:
            raise ValueError(f"Receipt {receipt_id} not found")

        if receipt.is_closed:
            raise ValueError(f"Receipt {receipt_id} is already closed")

        receipt.currency = currency

        receipt.close()
        self.receipt_repository.update_receipt(receipt)

        return receipt

    def get_receipt(self, receipt_id: UUID) -> Optional[Receipt]:
        return self.receipt_repository.get_receipt(receipt_id)

    def get_receipts_by_shift(self, shift_id: UUID) -> List[Receipt]:
        return self.receipt_repository.get_open_receipts_by_shift(shift_id)
