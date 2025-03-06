from abc import ABC, abstractmethod

from models import Receipt


class CampaignStrategy(ABC):
    """Abstract base class for different campaign strategies"""

    @abstractmethod
    def apply(self, receipt: Receipt) -> None:
        """Apply the campaign to the given receipt."""
        pass
