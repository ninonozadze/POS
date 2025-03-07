import uuid

from fastapi import APIRouter, Depends, HTTPException

from app.domain.dto.cashier_dto import ShiftReceiptsResponse, UpdateItemQuantityRequest
from app.domain.dto.receipt_dto import (
    AddItemRequest,
    CloseReceiptRequest,
    CreateReceiptRequest,
    ReceiptResponse,
)
from app.domain.dto.shift_dto import OpenShiftRequest, ShiftResponse
from app.exceptions import (
    ReceiptClosedError,
    ResourceNotFoundError,
)
from app.infra.dependencies import (
    get_campaign_service,
    get_receipt_service,
    get_shift_service,
)
from app.service.campaign_service import CampaignService
from app.service.receipt_service import ReceiptService
from app.service.shift_service import ShiftService

cashier_api = APIRouter()


@cashier_api.post("/shift", response_model=ShiftResponse, status_code=201)
def open_shift(
        request: OpenShiftRequest,
        shift_service: ShiftService = Depends(get_shift_service)
) -> ShiftResponse:
    try:
        shift = shift_service.open_shift(request.cashier_id)
        return ShiftResponse.from_domain(shift)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@cashier_api.post("/shift/{shift_id}/close", response_model=ShiftResponse)
def close_shift(
        shift_id: uuid.UUID,
        shift_service: ShiftService = Depends(get_shift_service)
) -> ShiftResponse:
    try:
        shift = shift_service.close_shift(shift_id)
        return ShiftResponse.from_domain(shift)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


# Receipt endpoints
@cashier_api.post("/receipt", response_model=ReceiptResponse, status_code=201)
def create_receipt(
        request: CreateReceiptRequest,
        receipt_service: ReceiptService = Depends(get_receipt_service)
) -> ReceiptResponse:
    try:
        receipt = receipt_service.create_receipt(request.cashier_id,
                                                 request.customer_id)
        return ReceiptResponse.model_validate(receipt)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@cashier_api.post("/receipt/{receipt_id}/add-item", response_model=ReceiptResponse)
def add_item_to_receipt(
        receipt_id: uuid.UUID,
        request: AddItemRequest,
        receipt_service: ReceiptService = Depends(get_receipt_service)
) -> ReceiptResponse:
    try:
        receipt = receipt_service.add_item_to_receipt(
            receipt_id,
            request.product_id,
            request.quantity
        )
        return ReceiptResponse.model_validate(receipt)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@cashier_api.delete("/receipt/{receipt_id}/items/{item_id}",
                    response_model=ReceiptResponse)
def remove_item_from_receipt(
        receipt_id: uuid.UUID,
        item_id: uuid.UUID,
        receipt_service: ReceiptService = Depends(get_receipt_service)
) -> ReceiptResponse:
    try:
        receipt = receipt_service.remove_item(receipt_id, item_id)
        return ReceiptResponse.model_validate(receipt)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@cashier_api.put("/receipt/{receipt_id}/items/{item_id}",
                 response_model=ReceiptResponse)
def update_item_quantity(
        receipt_id: uuid.UUID,
        item_id: uuid.UUID,
        request: UpdateItemQuantityRequest,
        receipt_service: ReceiptService = Depends(get_receipt_service)
) -> ReceiptResponse:
    try:
        receipt = receipt_service.update_item_quantity(
            receipt_id,
            item_id,
            request.quantity
        )
        return ReceiptResponse.model_validate(receipt)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@cashier_api.post("/receipt/{receipt_id}/close", response_model=ReceiptResponse)
def close_receipt(
        receipt_id: uuid.UUID,
        request: CloseReceiptRequest,
        receipt_service: ReceiptService = Depends(get_receipt_service)
) -> ReceiptResponse:
    try:
        receipt = receipt_service.close_receipt(receipt_id, request.currency)
        return ReceiptResponse.model_validate(receipt)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@cashier_api.post("/receipt/{receipt_id}/apply-campaigns",
                  response_model=ReceiptResponse)
def apply_all_active_campaigns(
        receipt_id: uuid.UUID,
        receipt_service: ReceiptService = Depends(get_receipt_service),
        campaign_service: CampaignService = Depends(get_campaign_service)
) -> ReceiptResponse:
    try:
        receipt = receipt_service.get_receipt(receipt_id)
        if not receipt:
            raise ResourceNotFoundError("Receipt", str(receipt_id))

        if receipt.is_closed:
            raise ReceiptClosedError(str(receipt_id), "apply campaigns")

        # Apply campaigns to the receipt (in memory)
        receipt = campaign_service.apply_campaigns_to_receipt(receipt)

        # Save the changes to the database
        receipt_service.update_receipt(receipt)

        return ReceiptResponse.model_validate(receipt)
    except (ValueError, ResourceNotFoundError, ReceiptClosedError) as e:
        if isinstance(e, ValueError):
            raise HTTPException(status_code=400, detail=str(e))
        raise e


@cashier_api.delete("/receipt/{receipt_id}", status_code=204)
def cancel_receipt(
        receipt_id: uuid.UUID,
        receipt_service: ReceiptService = Depends(get_receipt_service)
) -> None:
    try:
        receipt = receipt_service.get_receipt(receipt_id)
        if not receipt:
            raise ResourceNotFoundError("Receipt", str(receipt_id))

        if receipt.is_closed:
            raise ReceiptClosedError(str(receipt_id), "cancel")

        receipt_service.cancel_receipt(receipt_id)
    except (ValueError, ResourceNotFoundError, ReceiptClosedError) as e:
        if isinstance(e, ValueError):
            raise HTTPException(status_code=400, detail=str(e))
        raise e


@cashier_api.get("/receipt/{receipt_id}", response_model=ReceiptResponse)
def get_receipt(
        receipt_id: uuid.UUID,
        receipt_service: ReceiptService = Depends(get_receipt_service)
) -> ReceiptResponse:
    receipt = receipt_service.get_receipt(receipt_id)
    if not receipt:
        raise ResourceNotFoundError("Receipt", str(receipt_id))
    return ReceiptResponse.model_validate(receipt)


@cashier_api.get("/shift/{shift_id}/receipts", response_model=ShiftReceiptsResponse)
def get_shift_receipts(
        shift_id: uuid.UUID,
        shift_service: ShiftService = Depends(get_shift_service),
        receipt_service: ReceiptService = Depends(get_receipt_service)
) -> ShiftReceiptsResponse:
    shift = shift_service.get_shift(shift_id)
    if not shift:
        raise ResourceNotFoundError("Shift", str(shift_id))

    receipts = receipt_service.get_receipts_by_shift(shift_id)
    return ShiftReceiptsResponse(
        shift_id=shift_id,
        receipts=[ReceiptResponse.model_validate(receipt) for receipt in receipts]
    )
