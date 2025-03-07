from typing import Any, Dict, List, cast
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException

from app.domain.campaigns.buy_n_get_n import BuyNGetNCampaign
from app.domain.campaigns.combo_campaign import ComboCampaign
from app.domain.campaigns.discount_campaign import DiscountCampaign
from app.domain.dto.campaign_dto import (
    BuyNGetNCampaignRequest,
    CampaignResponse,
    ComboCampaignRequest,
    ProductDiscountCampaignRequest,
    ThresholdDiscountCampaignRequest,
)
from app.exceptions import ResourceNotFoundError
from app.infra.dependencies import get_campaign_service
from app.service.campaign_service import CampaignService

campaigns_api = APIRouter()


# Endpoint implementations
@campaigns_api.post("/buy-n-get-n", response_model=CampaignResponse)
def create_buy_n_get_n_campaign(
        request: BuyNGetNCampaignRequest,
        campaign_service: CampaignService = Depends(get_campaign_service)
) -> CampaignResponse:
    try:
        campaign_id = campaign_service.create_buy_n_get_n_campaign(
            name=request.name,
            product_id=request.product_id,
            required_quantity=request.required_quantity,
            start_date=request.start_date,
            end_date=request.end_date
        )

        campaign = campaign_service.get_campaign(campaign_id)
        if not campaign:
            raise HTTPException(status_code=500, detail="Failed to create campaign")

        return CampaignResponse(
            id=campaign.id,
            name=campaign.name,
            is_active=campaign.is_active,
            start_date=campaign.start_date,
            end_date=campaign.end_date,
            created_at=campaign.created_at,
            updated_at=campaign.updated_at,
            type="BuyNGetN",
            details={
                "product_id": str(campaign.product_id) if campaign.product_id else "",
                "required_quantity": campaign.required_quantity if
                campaign.required_quantity else 0
            }
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@campaigns_api.post("/combo", response_model=CampaignResponse)
def create_combo_campaign(
        request: ComboCampaignRequest,
        campaign_service: CampaignService = Depends(get_campaign_service)
) -> CampaignResponse:
    try:
        campaign_id = campaign_service.create_combo_campaign(
            name=request.name,
            product_ids=request.product_ids,
            discount_percentage=request.discount_percentage,
            start_date=request.start_date,
            end_date=request.end_date
        )

        campaign = campaign_service.get_campaign(campaign_id)
        if not campaign:
            raise HTTPException(status_code=500, detail="Failed to create campaign")

        # Type-safe access to campaign.discount_percentage
        combo_campaign = cast(ComboCampaign, campaign)
        discount_percentage = combo_campaign.discount_percentage
        display_percentage = 0.0
        if discount_percentage is not None:
            display_percentage = float(discount_percentage * 100)

        return CampaignResponse(
            id=campaign.id,
            name=campaign.name,
            is_active=campaign.is_active,
            start_date=campaign.start_date,
            end_date=campaign.end_date,
            created_at=campaign.created_at,
            updated_at=campaign.updated_at,
            type="Combo",
            details={
                "product_ids": [str(pid) for pid in combo_campaign.product_ids],
                "discount_percentage": display_percentage
            }
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@campaigns_api.post("/product-discount", response_model=CampaignResponse)
def create_product_discount_campaign(
        request: ProductDiscountCampaignRequest,
        campaign_service: CampaignService = Depends(get_campaign_service)
) -> CampaignResponse:
    try:
        campaign_id = campaign_service.create_product_discount_campaign(
            name=request.name,
            product_ids=request.product_ids,
            discount_percentage=request.discount_percentage,
            start_date=request.start_date,
            end_date=request.end_date
        )

        campaign = campaign_service.get_campaign(campaign_id)
        if not campaign:
            raise HTTPException(status_code=500, detail="Failed to create campaign")

        # Type-safe access to discount_percentage
        discount_campaign = cast(DiscountCampaign, campaign)
        discount_percentage = discount_campaign.discount_percentage
        display_percentage = 0.0
        if discount_percentage is not None:
            display_percentage = float(discount_percentage * 100)

        return CampaignResponse(
            id=campaign.id,
            name=campaign.name,
            is_active=campaign.is_active,
            start_date=campaign.start_date,
            end_date=campaign.end_date,
            created_at=campaign.created_at,
            updated_at=campaign.updated_at,
            type="ProductDiscount",
            details={
                "product_ids": [str(pid) for pid in
                                discount_campaign.product_ids] if
                discount_campaign.product_ids else [],
                "discount_percentage": display_percentage
            }
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@campaigns_api.post("/threshold-discount", response_model=CampaignResponse)
def create_threshold_discount_campaign(
        request: ThresholdDiscountCampaignRequest,
        campaign_service: CampaignService = Depends(get_campaign_service)
) -> CampaignResponse:
    try:
        campaign_id = campaign_service.create_threshold_discount_campaign(
            name=request.name,
            threshold_amount=request.threshold_amount,
            threshold_discount_percentage=request.threshold_discount_percentage,
            start_date=request.start_date,
            end_date=request.end_date
        )

        campaign = campaign_service.get_campaign(campaign_id)
        if not campaign:
            raise HTTPException(status_code=500, detail="Failed to create campaign")

        discount_campaign = cast(DiscountCampaign, campaign)
        threshold_discount = discount_campaign.threshold_discount_percentage
        display_percentage = 0.0
        if threshold_discount is not None:
            display_percentage = float(threshold_discount * 100)

        return CampaignResponse(
            id=campaign.id,
            name=campaign.name,
            is_active=campaign.is_active,
            start_date=campaign.start_date,
            end_date=campaign.end_date,
            created_at=campaign.created_at,
            updated_at=campaign.updated_at,
            type="ThresholdDiscount",
            details={
                "threshold_amount": discount_campaign.threshold_amount,
                "threshold_discount_percentage": display_percentage
            }
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@campaigns_api.post("/{campaign_id}/deactivate")
def deactivate_campaign(
        campaign_id: UUID,
        campaign_service: CampaignService = Depends(get_campaign_service)
) -> Dict[str, str]:
    success = campaign_service.deactivate_campaign(campaign_id)
    if not success:
        raise ResourceNotFoundError("Campaign", str(campaign_id))

    return {"status": "success", "message": "Campaign deactivated successfully"}


@campaigns_api.get("/active", response_model=List[CampaignResponse])
def list_active_campaigns(
        campaign_service: CampaignService = Depends(get_campaign_service)
) -> List[CampaignResponse]:
    active_campaigns = campaign_service.list_active_campaigns()

    response: List[CampaignResponse] = []
    for campaign in active_campaigns:
        details: Dict[str, Any] = {}

        if isinstance(campaign, BuyNGetNCampaign):
            campaign_type = "BuyNGetN"
            details = {
                "product_id": str(campaign.product_id) if campaign.product_id else "",
                "required_quantity": campaign.required_quantity if
                campaign.required_quantity else 0
            }
        elif isinstance(campaign, ComboCampaign):
            campaign_type = "Combo"
            discount = campaign.discount_percentage
            display_percentage = 0.0
            if discount is not None:
                display_percentage = float(discount * 100)
            details = {
                "product_ids": [str(pid) for pid in campaign.product_ids],
                "discount_percentage": display_percentage
            }
        elif isinstance(campaign, DiscountCampaign):
            if campaign.product_ids and campaign.discount_percentage is not None:
                campaign_type = "ProductDiscount"
                display_percentage = float(campaign.discount_percentage * 100)
                details = {
                    "product_ids": [str(pid) for pid in campaign.product_ids],
                    "discount_percentage": display_percentage
                }
            elif (campaign.threshold_amount is not None and
                  campaign.threshold_discount_percentage is not None):
                campaign_type = "ThresholdDiscount"
                display_percentage = float(campaign.threshold_discount_percentage * 100)
                details = {
                    "threshold_amount": campaign.threshold_amount,
                    "threshold_discount_percentage": display_percentage
                }
            else:
                campaign_type = "Discount"
                details = {"note": "Custom discount configuration"}
        else:
            campaign_type = campaign.__class__.__name__.replace("Campaign", "")

        response.append(CampaignResponse(
            id=campaign.id,
            name=campaign.name,
            is_active=campaign.is_active,
            start_date=campaign.start_date,
            end_date=campaign.end_date,
            created_at=campaign.created_at,
            updated_at=campaign.updated_at,
            type=campaign_type,
            details=details
        ))

    return response


@campaigns_api.get("/{campaign_id}", response_model=CampaignResponse)
def get_campaign(
        campaign_id: UUID,
        campaign_service: CampaignService = Depends(get_campaign_service)
) -> CampaignResponse:
    campaign = campaign_service.get_campaign(campaign_id)
    if not campaign:
        raise ResourceNotFoundError("Campaign", str(campaign_id))

    details: Dict[str, Any] = {}

    if isinstance(campaign, BuyNGetNCampaign):
        campaign_type = "BuyNGetN"
        details = {
            "product_id": str(campaign.product_id) if campaign.product_id else "",
            "required_quantity": campaign.required_quantity if
            campaign.required_quantity else 0
        }
    elif isinstance(campaign, ComboCampaign):
        campaign_type = "Combo"
        discount = campaign.discount_percentage
        display_percentage = 0.0
        if discount is not None:
            display_percentage = float(discount * 100)
        details = {
            "product_ids": [str(pid) for pid in campaign.product_ids],
            "discount_percentage": display_percentage
        }
    elif isinstance(campaign, DiscountCampaign):
        if campaign.product_ids and campaign.discount_percentage is not None:
            campaign_type = "ProductDiscount"
            display_percentage = float(campaign.discount_percentage * 100)
            details = {
                "product_ids": [str(pid) for pid in campaign.product_ids],
                "discount_percentage": display_percentage
            }
        elif (campaign.threshold_amount is not None and
              campaign.threshold_discount_percentage is not None):
            campaign_type = "ThresholdDiscount"
            display_percentage = float(campaign.threshold_discount_percentage * 100)
            details = {
                "threshold_amount": campaign.threshold_amount,
                "threshold_discount_percentage": display_percentage
            }
        else:
            campaign_type = "Discount"
            details = {"note": "Custom discount configuration"}
    else:
        campaign_type = campaign.__class__.__name__.replace("Campaign", "")

    return CampaignResponse(
        id=campaign.id,
        name=campaign.name,
        is_active=campaign.is_active,
        start_date=campaign.start_date,
        end_date=campaign.end_date,
        created_at=campaign.created_at,
        updated_at=campaign.updated_at,
        type=campaign_type,
        details=details
    )
