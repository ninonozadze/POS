from uuid import UUID

from app.domain.campaigns.campaign_strategy import CampaignStrategy
from app.domain.models.receipt import Receipt


class BuyNGetNCampaign(CampaignStrategy):
    """Buy N items and get N for free"""

    def __init__(self, product_id: UUID, buy_n: int, get_n: int):
        self.product_id = product_id
        self.buy_n = buy_n
        self.get_n = get_n

    def apply(self, receipt: Receipt) -> None:
        for item in receipt.items:
            if item.product_id == self.product_id:
                free_items = (item.quantity // (self.buy_n + self.get_n)) * self.get_n
                item_discount = free_items * item.unit_price
                item.discount += item_discount
                item.final_price -= item_discount
                receipt.apply_discount(item_discount)
