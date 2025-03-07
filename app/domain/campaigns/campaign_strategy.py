from abc import ABC, abstractmethod
from datetime import datetime
from typing import List, Optional
from uuid import UUID, uuid4

from app.domain.models.receipt import Receipt


class CampaignStrategy(ABC):
    """Abstract base class for different campaign strategies"""

    def __init__(self,
                 name: str,
                 start_date: datetime,
                 end_date: Optional[datetime] = None):
        self.id: UUID = uuid4()
        self.name: str = name

        # Ensure datetime objects are timezone-consistent
        self.start_date: datetime = self._normalize_datetime(start_date)
        self.end_date: Optional[datetime] = self._normalize_datetime(
            end_date) if end_date else None

        self.is_active: bool = True
        self.created_at: datetime = self._get_now()
        self.updated_at: datetime = self._get_now()

        self.product_id: Optional[UUID] = None  # For BuyNGetNCampaign
        self.required_quantity: Optional[int] = None  # For BuyNGetNCampaign

        self.product_ids: List[UUID] = []  # For ComboCampaign and DiscountCampaign
        self.discount_percentage: Optional[
            float] = None  # For ComboCampaign and DiscountCampaign

        self.threshold_amount: Optional[float] = None  # For DiscountCampaign
        self.threshold_discount_percentage: Optional[
            float] = None  # For DiscountCampaign

    def _normalize_datetime(self, dt: Optional[datetime]) -> Optional[datetime]:
        if dt is None:
            return None

        if dt.tzinfo is not None:
            return dt.replace(tzinfo=None)
        return dt

    def _get_now(self) -> datetime:
        return datetime.now().replace(tzinfo=None)

    def is_valid(self) -> bool:
        now = self._get_now()

        if not self.is_active:
            return False
        if self.start_date > now:
            return False
        if self.end_date and self.end_date < now:
            return False
        return True

    def deactivate(self) -> None:
        self.is_active = False
        self.updated_at = self._get_now()

    @abstractmethod
    def apply(self, receipt: Receipt) -> None:
        pass