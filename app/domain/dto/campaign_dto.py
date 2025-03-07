from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel, Field, validator


class BaseCampaignRequest(BaseModel):
    name: str
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None


class BuyNGetNCampaignRequest(BaseCampaignRequest):
    product_id: UUID
    required_quantity: int = Field(1, gt=0)

    @validator('required_quantity')
    def validate_required_quantity(cls, v: int) -> int:
        if v <= 0:
            raise ValueError('Required quantity must be positive')
        return v


class ComboCampaignRequest(BaseCampaignRequest):
    product_ids: List[UUID] = Field(default_factory=list)
    discount_percentage: float = Field(0.0, gt=0,
                                       le=100)

    @validator('product_ids')
    def validate_product_ids(cls, v: List[UUID]) -> List[UUID]:
        if len(v) < 2:
            raise ValueError('Product IDs must contain at least 2 items')
        return v

    @validator('discount_percentage')
    def validate_discount_percentage(cls, v: float) -> float:
        if v <= 0 or v > 100:
            raise ValueError('Discount percentage must be between 0 and 100')
        return v


class ProductDiscountCampaignRequest(BaseCampaignRequest):
    # Same issue here, use validator instead of min_items
    product_ids: List[UUID] = Field(default_factory=list)
    discount_percentage: float = Field(0.0, gt=0, le=100)

    @validator('product_ids')
    def validate_product_ids(cls, v: List[UUID]) -> List[UUID]:
        if len(v) < 1:
            raise ValueError('Product IDs must contain at least 1 item')
        return v

    @validator('discount_percentage')
    def validate_discount_percentage(cls, v: float) -> float:
        if v <= 0 or v > 100:
            raise ValueError('Discount percentage must be between 0 and 100')
        return v


class ThresholdDiscountCampaignRequest(BaseCampaignRequest):
    threshold_amount: float = Field(0.0, gt=0)
    threshold_discount_percentage: float = Field(0.0, gt=0, le=100)

    @validator('threshold_amount')
    def validate_threshold_amount(cls, v: float) -> float:
        if v <= 0:
            raise ValueError('Threshold amount must be positive')
        return v

    @validator('threshold_discount_percentage')
    def validate_threshold_discount_percentage(cls, v: float) -> float:
        if v <= 0 or v > 100:
            raise ValueError('Threshold discount percentage must be between 0 and 100')
        return v


class CampaignResponse(BaseModel):
    id: UUID
    name: str
    is_active: bool
    start_date: datetime
    end_date: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    type: str
    details: Dict[str, Any]
