from datetime import datetime, timedelta
from uuid import UUID

import pytest

from app.domain.campaigns.campaign_strategy import CampaignStrategy
from app.domain.models.receipt import Receipt


# Create a concrete subclass for testing
class MockCampaignStrategy(CampaignStrategy):
    def apply(self, receipt: Receipt) -> None:
        pass  # No-op for testing


@pytest.fixture
def active_campaign():
    """Fixture to create an active campaign"""
    return MockCampaignStrategy(
        name="Test Campaign",
        start_date=datetime.now() - timedelta(days=1),  # Active
        end_date=datetime.now() + timedelta(days=1)
    )


@pytest.fixture
def expired_campaign():
    """Fixture to create an expired campaign"""
    return MockCampaignStrategy(
        name="Expired Campaign",
        start_date=datetime.now() - timedelta(days=10),
        end_date=datetime.now() - timedelta(days=5)  # Already expired
    )


@pytest.fixture
def future_campaign():
    """Fixture to create a campaign that hasn't started yet"""
    return MockCampaignStrategy(
        name="Future Campaign",
        start_date=datetime.now() + timedelta(days=5),  # Starts in the future
        end_date=datetime.now() + timedelta(days=10)
    )


def test_campaign_initialization(active_campaign):
    """Test campaign initialization"""
    assert isinstance(active_campaign.id, UUID)
    assert active_campaign.name == "Test Campaign"
    assert active_campaign.is_active is True
    assert active_campaign.created_at is not None
    assert active_campaign.updated_at is not None


def test_campaign_is_valid(active_campaign, expired_campaign, future_campaign):
    """Test campaign validity conditions"""
    assert active_campaign.is_valid() is True
    assert expired_campaign.is_valid() is False
    assert future_campaign.is_valid() is False


def test_campaign_deactivation(active_campaign):
    """Test deactivating a campaign"""
    assert active_campaign.is_active is True

    active_campaign.deactivate()

    assert active_campaign.is_active is False
    # Ensure timestamp updates
    assert active_campaign.updated_at >= active_campaign.created_at
