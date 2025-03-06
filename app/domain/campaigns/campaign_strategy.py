from abc import ABC, abstractmethod
from datetime import datetime
from typing import Optional
from uuid import uuid4

from app.domain.models.receipt import Receipt


class CampaignStrategy(ABC):
    """Abstract base class for different campaign strategies"""

    def __init__(self,
                 name: str,
                 start_date: datetime,
                 end_date: Optional[datetime] = None):
        self.id = uuid4()
        self.name = name
        self.start_date = start_date
        self.end_date = end_date
        self.is_active = True
        self.created_at = datetime.now()
        self.updated_at = datetime.now()

    def is_valid(self) -> bool:
        """Check if campaign is currently valid based on dates and active status"""
        now = datetime.now()
        if not self.is_active:
            return False
        if self.start_date > now:
            return False
        if self.end_date and self.end_date < now:
            return False
        return True

    def deactivate(self) -> None:
        """Deactivate the campaign"""
        self.is_active = False
        self.updated_at = datetime.now()

    @abstractmethod
    def apply(self, receipt: Receipt) -> None:
        """Apply the campaign to the given receipt."""
        pass