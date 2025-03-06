from abc import ABC, abstractmethod
from decimal import Decimal
from uuid import UUID
from typing import List
from models import Product, ReceiptItem, Receipt


class CampaignStrategy(ABC):
    """Abstract base class for different campaign strategies"""

    @abstractmethod
    def apply(self, receipt: Receipt) -> None:
        """Apply the campaign to the given receipt."""
        pass