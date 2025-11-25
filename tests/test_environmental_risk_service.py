import pytest
from unittest.mock import MagicMock
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from services.environmental_risk_service import EnvironmentalRiskService

def test_environmental_risk_service_inherits_db_service_methods():
    service = EnvironmentalRiskService()
    service.model = MagicMock()
    service.model.__name__ = "EnvironmentalRiskModel"

    # Test create method
    data = {"field": "value"}
    service.model.return_value.save = MagicMock()
    service.create(data)
    service.model.return_value.save.assert_called_once()

    # Test get_all method - configure properly
    service.model.objects = MagicMock()
    service.model.objects.filter.return_value = service.model.objects
    service.model.objects.order_by.return_value = service.model.objects
    service.model.objects.count.return_value = 2
    service.model.objects.skip.return_value.limit.return_value = ["item1", "item2"]
    
    # Call get_all with filters to trigger the filter call
    result = service.get_all(filters={"test": "value"})
    service.model.objects.filter.assert_called()

def test_environmental_risk_service_update_and_delete():
    service = EnvironmentalRiskService()
    service.model = MagicMock()
    service.model.__name__ = "EnvironmentalRiskModel"

    # Test update with valid UUID
    mock_item = MagicMock()
    service.model.objects.get = MagicMock(return_value=mock_item)
    mock_item.save = MagicMock()

    result = service.update("123e4567-e89b-12d3-a456-426614174000", {"field": "new_value"})
    service.model.objects.get.assert_called_once()
    mock_item.save.assert_called_once()
    assert result == mock_item

    # Test delete
    service.model.objects.get = MagicMock(return_value=mock_item)
    mock_item.delete = MagicMock()

    result = service.delete("123e4567-e89b-12d3-a456-426614174000")
    service.model.objects.get.assert_called_once()
    mock_item.delete.assert_called_once()
    assert result is True

def test_get_by_house_calls_get_by_reference():
    service = EnvironmentalRiskService()
    service.get_by_reference = MagicMock(return_value="result")
    result = service.get_by_house("house_id")
    service.get_by_reference.assert_called_once_with("house", "house_id", 1, 10, None)
    assert result == "result"

def test_environmental_risk_service_update_not_found():
    service = EnvironmentalRiskService()
    service.model = MagicMock()
    service.model.__name__ = "EnvironmentalRiskModel"
    service.model.objects.get.side_effect = Exception("Not found")

    result = service.update("invalid-id", {"field": "value"})
    assert result is None

def test_environmental_risk_service_delete_not_found():
    service = EnvironmentalRiskService()
    service.model = MagicMock()
    service.model.__name__ = "EnvironmentalRiskModel"
    service.model.objects.get.side_effect = Exception("Not found")

    result = service.delete("invalid-id")
    assert result is False
