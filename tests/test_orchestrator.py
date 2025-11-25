import pytest
from unittest.mock import MagicMock
from services.orchestrator.property_risk_orchestrator import PropertyRiskOrchestrator

@pytest.fixture
def risk_orchestrator():
    return PropertyRiskOrchestrator()

def test_collect_risk_data_success(risk_orchestrator):
    risk_orchestrator.tree_service.calculate_risk = MagicMock(return_value={"success": True, "analysis": {"risk_score": 75}})
    risk_orchestrator.solar_service.analyze_property = MagicMock(return_value={"success": True, "analysis": {"has_solar_panels": True}})
    risk_orchestrator.storm_service.calculate_risk = MagicMock(return_value={"success": True, "analysis": {"risk_score": 45}})

    result = risk_orchestrator.collect_risk_data("1234AB", 42)

    assert "tree_risk" in result["data"]["data"]
    assert "solar_risk" in result["data"]["data"]
    assert "storm_risk" in result["data"]["data"]
    assert result["data"]["data"]["tree_risk"]["value"] == 75
    assert result["data"]["data"]["solar_risk"]["value"] == 20
    assert result["data"]["data"]["storm_risk"]["value"] == 45

def test_collect_risk_data_solar_failure(risk_orchestrator):
    risk_orchestrator.tree_service.calculate_risk = MagicMock(return_value={"success": True, "analysis": {"risk_score": 75}})
    risk_orchestrator.solar_service.analyze_property = MagicMock(return_value={"success": False, "error": "Solar service error"})
    risk_orchestrator.storm_service.calculate_risk = MagicMock(return_value={"success": True, "analysis": {"risk_score": 45}})

    result = risk_orchestrator.collect_risk_data("1234AB", 42)

    assert result["success"] is False
    assert "error" in result
    assert result["data"] is None
