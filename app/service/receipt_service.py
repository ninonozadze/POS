from typing import List, Optional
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
            unit_price=product.price
        )

        self.receipt_repository.add_receipt_item(item)

        receipt.add_item(item)
        self.receipt_repository.update_receipt(receipt)

        return receipt

    def update_receipt(self, receipt: Receipt) -> Receipt:
        self.receipt_repository.update_receipt(receipt)
        for item in receipt.items:
            if item.is_new == True:
                self.receipt_repository.add_receipt_item(item)
                item.is_new = False
            else:
                self.receipt_repository.update_receipt_item(item)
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

    def apply_discount(self, receipt_id: UUID, discount_amount: float) -> Receipt:
        receipt = self.receipt_repository.get_receipt(receipt_id)
        if not receipt:
            raise ValueError(f"Receipt {receipt_id} not found")

        if receipt.is_closed:
            raise ValueError("Cannot apply discount to a closed receipt")

        if discount_amount < 0:
            raise ValueError("Discount amount cannot be negative")

        if discount_amount > receipt.total_price:
            raise ValueError("Discount amount cannot exceed total price")

        receipt.apply_discount(discount_amount)
        self.receipt_repository.update_receipt(receipt)

        return receipt

    def apply_item_discount(self,
                            receipt_id: UUID,
                            item_id: UUID,
                            discount_amount: float) -> Receipt:
        receipt = self.receipt_repository.get_receipt(receipt_id)
        if not receipt:
            raise ValueError(f"Receipt {receipt_id} not found")

        if receipt.is_closed:
            raise ValueError("Cannot apply discount to a closed receipt")

        # Find the item in the receipt
        item = None
        for i in receipt.items:
            if i.id == item_id:
                item = i
                break

        if not item:
            raise ValueError(f"Item {item_id} not found in receipt {receipt_id}")

        if discount_amount < 0:
            raise ValueError("Discount amount cannot be negative")

        if discount_amount > item.total_price:
            raise ValueError("Discount amount cannot exceed item total price")

        # Apply discount to the item
        item.discount = discount_amount
        item.final_price = item.total_price - discount_amount

        # Recalculate receipt totals
        receipt.recalculate_totals()
        self.receipt_repository.update_receipt(receipt)

        return receipt

    def cancel_receipt(self, receipt_id: UUID) -> None:
        receipt = self.receipt_repository.get_receipt(receipt_id)
        if not receipt:
            raise ValueError(f"Receipt {receipt_id} not found")

        if receipt.is_closed:
            raise ValueError("Cannot cancel a closed receipt")

        # In a real implementation, you might want to mark the receipt as cancelled
        # rather than deleting it completely
        self.receipt_repository.delete_receipt(receipt_id)

    def remove_item(self, receipt_id: UUID, item_id: UUID) -> Receipt:
        receipt = self.receipt_repository.get_receipt(receipt_id)
        if not receipt:
            raise ValueError(f"Receipt {receipt_id} not found")

        if receipt.is_closed:
            raise ValueError("Cannot remove items from a closed receipt")

        # Find the item in the receipt
        item_found = False
        for i, item in enumerate(receipt.items):
            if item.id == item_id:
                del receipt.items[i]
                item_found = True
                break

        if not item_found:
            raise ValueError(f"Item {item_id} not found in receipt {receipt_id}")

        # Delete the item from the repository
        self.receipt_repository.delete_receipt_item(item_id)

        # Recalculate receipt totals
        receipt.recalculate_totals()
        self.receipt_repository.update_receipt(receipt)

        return receipt

    def update_item_quantity(self,
                             receipt_id: UUID,
                             item_id: UUID,
                             new_quantity: int) -> Receipt:
        if new_quantity <= 0:
            raise ValueError("Quantity must be positive")

        receipt = self.receipt_repository.get_receipt(receipt_id)
        if not receipt:
            raise ValueError(f"Receipt {receipt_id} not found")

        if receipt.is_closed:
            raise ValueError("Cannot update items in a closed receipt")

        # Find the item in the receipt
        item = None
        for i in receipt.items:
            if i.id == item_id:
                item = i
                break

        if not item:
            raise ValueError(f"Item {item_id} not found in receipt {receipt_id}")

        # Update the item quantity and recalculate prices
        original_unit_price = item.unit_price
        item.quantity = new_quantity
        item.total_price = original_unit_price * new_quantity

        # If there was a discount, recalculate the final price
        if item.discount > 0:
            # Maintain the same discount percentage
            discount_percentage = item.discount / (item.total_price + item.discount)
            item.discount = item.total_price * discount_percentage
            item.final_price = item.total_price - item.discount
        else:
            item.final_price = item.total_price

        # Update the item in the repository
        self.receipt_repository.update_receipt_item(item)

        # Recalculate receipt totals
        receipt.recalculate_totals()
        self.receipt_repository.update_receipt(receipt)

        return receipt