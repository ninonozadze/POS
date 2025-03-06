from abc import ABC, abstractmethod
from typing import List
from models import Product, ReceiptItem, Receipt

class Campaign(ABC):
    def __init__(self, name: str, is_active: bool = True):
        self.name = name
        self.is_active = is_active

    @abstractmethod
    def apply(self, receipt: Receipt) -> None:
        """Apply the campaign to the given receipt."""
        pass