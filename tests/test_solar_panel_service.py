import pytest
from unittest.mock import MagicMock
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from services.solar_panel_service import SolarPanelService

def test_solar_panel_service_instantiation():
    service = SolarPanelService()
    assert service is not None

def test_solar_panel_service_inherits_db_service_methods():
    service = SolarPanelService()
    mock_model = MagicMock()
    mock_model.__name__ = "MockSolarPanel"
    service.model = mock_model

    data = {"field": "value"}
    mock_instance = MagicMock()
    mock_instance.pk = "123e4567-e89b-12d3-a456-426614174000"
    service.model.return_value = mock_instance
    mock_instance.save = MagicMock()
    service.create(data)
    mock_instance.save.assert_called_once()

    service.model.objects = MagicMock()
    service.model.objects.filter.return_value = service.model.objects
    service.model.objects.order_by.return_value = service.model.objects
    service.model.objects.count.return_value = 0
    service.model.objects.skip.return_value.limit.return_value = []
    service.get_all()

def test_solar_panel_service_update_and_delete():
    service = SolarPanelService()
    mock_model = MagicMock()
    mock_model.__name__ = "MockSolarPanel"
    service.model = mock_model

    mock_item = MagicMock()
    service.model.objects.get.return_value = mock_item
    mock_item.save = MagicMock()

    result = service.update("123e4567-e89b-12d3-a456-426614174000", {"field": "new_value"})
    service.model.objects.get.assert_called_once()
    mock_item.save.assert_called_once()
    assert result == mock_item

    service.model.objects.get.return_value = mock_item
    mock_item.delete = MagicMock()

    result = service.delete("123e4567-e89b-12d3-a456-426614174000")
    service.model.objects.get.assert_called()
    mock_item.delete.assert_called_once()
    assert result is True

def test_solar_panel_service_update_not_found():
    service = SolarPanelService()
    mock_model = MagicMock()
    mock_model.__name__ = "MockSolarPanel"
    service.model = mock_model
    service.model.objects.get.side_effect = Exception("Not found")

    result = service.update("invalid-id", {"field": "value"})
    assert result is None

def test_solar_panel_service_delete_not_found():
    service = SolarPanelService()
    mock_model = MagicMock()
    mock_model.__name__ = "MockSolarPanel"
    service.model = mock_model
    service.model.objects.get.side_effect = Exception("Not found")

    result = service.delete("invalid-id")
    assert result is False
