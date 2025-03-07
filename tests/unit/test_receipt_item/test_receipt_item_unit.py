# import unittest
# from uuid import uuid4
#
# from app.domain.models.receipt import ReceiptItem
#
#
# class TestReceiptItem(unittest.TestCase):
#
#     def setUp(self) -> None:
#         self.receipt_id = uuid4()
#         self.product_id = uuid4()
#         self.quantity = 10
#         self.unit_price = 5.0
#
#     def test_create_valid_receipt_item(self) -> None:
#         """Test creating a valid ReceiptItem"""
#         item = ReceiptItem.create(
#             receipt_id=self.receipt_id,
#             product_id=self.product_id,
#             quantity=self.quantity,
#             unit_price=self.unit_price
#         )
#         self.assertEqual(item.receipt_id, self.receipt_id)
#         self.assertEqual(item.product_id, self.product_id)
#         self.assertEqual(item.quantity, self.quantity)
#         self.assertEqual(item.unit_price, self.unit_price)
#         self.assertEqual(item.total_price, self.quantity * self.unit_price)
#         self.assertEqual(item.final_price, item.total_price)
#         self.assertEqual(item.discount, 0.0)
#
#     def test_create_valid_receipt_item_with_discount(self) -> None:
#         """Test creating a ReceiptItem with a discount"""
#         discount = 5.0
#         item = ReceiptItem.create(
#             receipt_id=self.receipt_id,
#             product_id=self.product_id,
#             quantity=self.quantity,
#             unit_price=self.unit_price,
#             discount=discount
#         )
#         self.assertEqual(item.final_price, item.total_price - discount)
#
#     def test_create_negative_quantity(self) -> None:
#         """Test creating a ReceiptItem with negative quantity should raise an error"""
#         with self.assertRaises(ValueError) as context:
#             ReceiptItem.create(
#                 receipt_id=self.receipt_id,
#                 product_id=self.product_id,
#                 quantity=-1,
#                 unit_price=self.unit_price
#             )
#         self.assertEqual(str(context.exception), "Quantity cannot be negative.")
#
#     def test_create_negative_unit_price(self) -> None:
#         """Test creating a ReceiptItem with
#         negative unit price should raise an error"""
#         with self.assertRaises(ValueError) as context:
#             ReceiptItem.create(
#                 receipt_id=self.receipt_id,
#                 product_id=self.product_id,
#                 quantity=self.quantity,
#                 unit_price=-1.0
#             )
#         self.assertEqual(str(context.exception), "Unit price cannot be negative.")
#
#     def test_create_negative_discount(self) -> None:
#         """Test creating a ReceiptItem with negative discount should raise an error"""
#         with self.assertRaises(ValueError) as context:
#             ReceiptItem.create(
#                 receipt_id=self.receipt_id,
#                 product_id=self.product_id,
#                 quantity=self.quantity,
#                 unit_price=self.unit_price,
#                 discount=-1.0
#             )
#         self.assertEqual(str(context.exception), "Discount cannot be negative.")
#
#     def test_create_negative_final_price(self) -> None:
#         """Test creating a ReceiptItem that results in
#         a negative final price after discount should raise an error"""
#         discount = 1000.0
#         with self.assertRaises(ValueError) as context:
#             ReceiptItem.create(
#                 receipt_id=self.receipt_id,
#                 product_id=self.product_id,
#                 quantity=self.quantity,
#                 unit_price=self.unit_price,
#                 discount=discount
#             )
#         self.assertEqual(str(context.exception),
#                          "Final price cannot be negative after discount.")
#
# if __name__ == "__main__":
#     unittest.main()
