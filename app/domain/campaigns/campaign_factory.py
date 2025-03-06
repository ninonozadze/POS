from datetime import datetime
from typing import Any, Dict, Optional

from app.domain.campaigns.buy_n_get_n_campaign import BuyNGetNCampaign
from app.domain.campaigns.campaign_strategy import CampaignStrategy
from app.domain.campaigns.combo_campaign import ComboCampaign
from app.domain.campaigns.discount_campaign import DiscountCampaign


class CampaignFactory:
    """Factory for creating different types of campaigns"""

    @staticmethod
    def create_campaign(
            campaign_type: str,
            name: str,
            start_date: datetime = datetime.now(),
            end_date: Optional[datetime] = None,
            **kwargs: Any
    ) -> CampaignStrategy:
        """
        Create a campaign of the specified type with the given parameters.

        Args:
            campaign_type: Type of campaign to create
            ('buy_n_get_n', 'combo', 'discount')
            name: Name of the campaign
            start_date: Start date of the campaign
            end_date: End date of the campaign
            **kwargs: Additional parameters specific to the campaign type

        Returns:
            An instance of the specified campaign type

        Raises:
            ValueError: If the campaign type is unknown
            or required parameters are missing
        """
        campaign_type = campaign_type.lower()

        if campaign_type == "buy_n_get_n":
            return CampaignFactory._create_buy_n_get_n_campaign(
                name, start_date, end_date, **kwargs
            )
        elif campaign_type == "combo":
            return CampaignFactory._create_combo_campaign(
                name, start_date, end_date, **kwargs
            )
        elif campaign_type == "discount":
            return CampaignFactory._create_discount_campaign(
                name, start_date, end_date, **kwargs
            )
        else:
            raise ValueError(f"Unknown campaign type: {campaign_type}")

    @staticmethod
    def _create_buy_n_get_n_campaign(
            name: str,
            start_date: datetime,
            end_date: Optional[datetime],
            **kwargs: Any
    ) -> BuyNGetNCampaign:
        """Create a BuyNGetN campaign"""
        required_params = {"product_id", "required_quantity"}
        CampaignFactory._validate_required_params(required_params, kwargs)

        product_id = kwargs["product_id"]
        required_quantity = kwargs["required_quantity"]

        return BuyNGetNCampaign(
            name=name,
            product_id=product_id,
            required_quantity=required_quantity,
            start_date=start_date,
            end_date=end_date
        )

    @staticmethod
    def _create_combo_campaign(
            name: str,
            start_date: datetime,
            end_date: Optional[datetime],
            **kwargs: Any
    ) -> ComboCampaign:
        """Create a Combo campaign"""
        required_params = {"product_ids", "discount_percentage"}
        CampaignFactory._validate_required_params(required_params, kwargs)

        product_ids = kwargs["product_ids"]
        discount_percentage = kwargs["discount_percentage"]

        return ComboCampaign(
            name=name,
            product_ids=product_ids,
            discount_percentage=discount_percentage,
            start_date=start_date,
            end_date=end_date
        )

    @staticmethod
    def _create_discount_campaign(
            name: str,
            start_date: datetime,
            end_date: Optional[datetime],
            **kwargs: Any
    ) -> DiscountCampaign:
        """Create a Discount campaign"""
        # For discount campaigns, we need to check that
        # at least one discount type is provided
        if not any(k in kwargs for k in ["product_ids", "threshold_amount"]):
            raise ValueError("Discount campaign requires either "
                             "product_ids or threshold_amount")

        # Product-specific discount checks
        if "product_ids" in kwargs and "discount_percentage" not in kwargs:
            raise ValueError("discount_percentage is required "
                             "when product_ids is provided")

        # Threshold-based discount checks
        if ("threshold_amount" in kwargs and
                "threshold_discount_percentage" not in kwargs):
            raise ValueError("threshold_discount_percentage is required "
                             "when threshold_amount is provided")

        # Extract parameters
        product_ids = kwargs.get("product_ids")
        discount_percentage = kwargs.get("discount_percentage")
        threshold_amount = kwargs.get("threshold_amount")
        threshold_discount_percentage = kwargs.get("threshold_discount_percentage")

        return DiscountCampaign(
            name=name,
            start_date=start_date,
            end_date=end_date,
            product_ids=product_ids,
            discount_percentage=discount_percentage,
            threshold_amount=threshold_amount,
            threshold_discount_percentage=threshold_discount_percentage
        )

    @staticmethod
    def _validate_required_params(required_params: set[Any],
                                  provided_params: Dict[str, Any]) -> None:
        """Validate that all required parameters are provided"""
        missing_params = required_params - set(provided_params.keys())
        if missing_params:
            raise ValueError(f"Missing required parameters: "
                             f"{', '.join(missing_params)}")