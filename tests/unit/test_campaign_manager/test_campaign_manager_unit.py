from unittest.mock import MagicMock
from uuid import uuid4

import pytest

from app.domain.campaigns.campaign_manager import CampaignManager
from app.domain.campaigns.campaign_strategy import CampaignStrategy
from app.domain.models.receipt import Receipt
from app.infra.repositories.campaign_repository import CampaignRepository


@pytest.fixture
def mock_campaign_repository():
    return MagicMock(spec=CampaignRepository)


@pytest.fixture
def campaign_manager(mock_campaign_repository):
    return CampaignManager(mock_campaign_repository)


@pytest.fixture
def mock_campaign():
    campaign = MagicMock(spec=CampaignStrategy)
    campaign.id = uuid4()
    return campaign


@pytest.fixture
def mock_receipt():
    return MagicMock(spec=Receipt)


def test_register_campaign(campaign_manager,
                           mock_campaign,
                           mock_campaign_repository):
    campaign_id = campaign_manager.register_campaign(mock_campaign)

    assert campaign_id == mock_campaign.id
    mock_campaign_repository.save_campaign.assert_called_once_with(mock_campaign)
    assert campaign_manager.campaigns_cache[campaign_id] == mock_campaign


def test_get_campaign_from_cache(campaign_manager,
                                 mock_campaign):
    campaign_manager.campaigns_cache[mock_campaign.id] = mock_campaign
    retrieved_campaign = campaign_manager.get_campaign(mock_campaign.id)

    assert retrieved_campaign == mock_campaign


def test_get_campaign_from_repository(campaign_manager,
                                      mock_campaign,
                                      mock_campaign_repository):
    mock_campaign_repository.get_campaign.return_value = mock_campaign
    retrieved_campaign = campaign_manager.get_campaign(mock_campaign.id)

    assert retrieved_campaign == mock_campaign
    assert campaign_manager.campaigns_cache[mock_campaign.id] == mock_campaign
    mock_campaign_repository.get_campaign.assert_called_once_with(mock_campaign.id)


def test_deactivate_campaign_success(campaign_manager,
                                     mock_campaign,
                                     mock_campaign_repository):
    campaign_manager.campaigns_cache[mock_campaign.id] = mock_campaign
    mock_campaign.deactivate = MagicMock()
    mock_campaign_repository.save_campaign = MagicMock()

    result = campaign_manager.deactivate_campaign(mock_campaign.id)

    assert result is True
    mock_campaign.deactivate.assert_called_once()
    mock_campaign_repository.save_campaign.assert_called_once_with(mock_campaign)


def test_deactivate_campaign_failure(campaign_manager,
                                     mock_campaign_repository):
    mock_campaign_repository.get_campaign.return_value = None
    unknown_uuid = uuid4()
    assert campaign_manager.deactivate_campaign(unknown_uuid) is False



def test_list_active_campaigns(campaign_manager,
                               mock_campaign_repository):
    active_campaigns = [MagicMock(spec=CampaignStrategy) for _ in range(3)]
    mock_campaign_repository.get_active_campaigns.return_value = active_campaigns

    result = campaign_manager.list_active_campaigns()
    assert result == active_campaigns
    mock_campaign_repository.get_active_campaigns.assert_called_once()


def test_apply_campaigns(campaign_manager,
                         mock_receipt,
                         mock_campaign_repository):
    campaign1 = MagicMock(spec=CampaignStrategy)
    campaign2 = MagicMock(spec=CampaignStrategy)
    mock_campaign_repository.get_active_campaigns.return_value = [campaign1, campaign2]

    campaign_manager.apply_campaigns(mock_receipt)

    mock_receipt.recalculate_totals.assert_called()
    campaign1.apply.assert_called_once_with(mock_receipt)
    campaign2.apply.assert_called_once_with(mock_receipt)


def test_delete_campaign(campaign_manager,
                         mock_campaign_repository):
    campaign_id = uuid4()
    campaign_manager.campaigns_cache[campaign_id] = MagicMock()
    mock_campaign_repository.delete_campaign.return_value = True

    result = campaign_manager.delete_campaign(campaign_id)
    assert result is True
    assert campaign_id not in campaign_manager.campaigns_cache
    mock_campaign_repository.delete_campaign.assert_called_once_with(campaign_id)


def test_update_campaign_success(campaign_manager,
                                 mock_campaign,
                                 mock_campaign_repository):
    mock_campaign_repository.save_campaign.return_value = True
    result = campaign_manager.update_campaign(mock_campaign)

    assert result is True
    assert campaign_manager.campaigns_cache[mock_campaign.id] == mock_campaign
    mock_campaign_repository.save_campaign.assert_called_once_with(mock_campaign)


def test_update_campaign_failure(campaign_manager,
                                 mock_campaign,
                                 mock_campaign_repository):
    mock_campaign_repository.save_campaign.return_value = False
    result = campaign_manager.update_campaign(mock_campaign)

    assert result is False
    assert mock_campaign.id not in campaign_manager.campaigns_cache
