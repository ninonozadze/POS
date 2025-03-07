from fastapi import Request

from app.service.product_service import ProductService
from app.service.receipt_service import ReceiptService
from app.service.shift_service import ShiftService


def products_service(request: Request) -> ProductService:
    service: ProductService = request.app.state.services["product"]
    return service

def receipt_service(request: Request) -> ReceiptService:
    service: ReceiptService = request.app.state.services["receipt"]
    return service

def shift_service(request: Request) -> ShiftService:
    service: ShiftService = request.app.state.services["shift"]
    return service
