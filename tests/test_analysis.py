import pytest
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from services.analysis.risk_analysis_service import RiskAnalysisService

# Test data
VALID_RISK_DATA = {
    "data": {
        "data": {
            "tree_risk": {
                "value": 75,
                "tree_count": 15,
                "coordinates": (52.1234, 5.5678)
            },
            "storm_risk": {
                "value": 45,
                "avg_wind_speed": 8.5,
                "coordinates": (52.1234, 5.5678)
            },
            "solar_risk": {
                "value": 20,
                "has_panels": True,
                "confidence": 0.8
            },
            "metadata": {
                "postcode": "1234AB",
                "house_number": 42
            }
        }
    }
}

INVALID_RISK_DATA = {
    "invalid": "data"
}

@pytest.fixture
def analyzer():
    """Create a RiskAnalysisService instance for testing"""
    return RiskAnalysisService()

def test_calculate_overall_risk_success(analyzer):
    """Test successful risk calculation"""
    result = analyzer.calculate_overall_risk(VALID_RISK_DATA)
    
    # Verify success
    assert result["success"] is True
    assert "analysis" in result
    
    # Verify analysis structure
    analysis = result["analysis"]
    assert "treeRisk" in analysis
    assert "stormRisk" in analysis
    assert "solarRisk" in analysis
    assert "overallRisk" in analysis
    assert "metadata" in analysis
    
    # Verify values
    assert analysis["treeRisk"]["value"] == 75
    assert analysis["treeRisk"]["level"] == "high"
    assert analysis["stormRisk"]["value"] == 45
    assert analysis["stormRisk"]["level"] == "moderate"
    assert analysis["solarRisk"]["value"] == 20
    assert analysis["solarRisk"]["level"] == "low"
    
    # Verify overall risk calculation
    # (75 + 45 + 20) / 3 = 46.7
    assert analysis["overallRisk"]["value"] == 46.7
    assert analysis["overallRisk"]["level"] == "moderate"

def test_calculate_overall_risk_invalid_data(analyzer):
    """Test handling of invalid input data"""
    result = analyzer.calculate_overall_risk(INVALID_RISK_DATA)
    
    assert result["success"] is False
    assert "error" in result
    assert "analysis" not in result

def test_calculate_overall_risk_missing_values(analyzer):
    """Test handling of missing values in input data"""
    # Create data with missing values
    incomplete_data = {
        "data": {
            "data": {
                "tree_risk": {"value": 75},  # Missing other fields
                "storm_risk": {"value": 45},  # Missing other fields
                "solar_risk": {"value": 20},  # Missing other fields
                "metadata": {"postcode": "1234AB"}  # Missing house number
            }
        }
    }

    result = analyzer.calculate_overall_risk(incomplete_data)

    # Should still calculate overall risk
    assert result["success"] is True
    assert result["analysis"]["overallRisk"]["value"] == 46.7
    
    # Missing fields should be None or default values
    assert "treeCount" not in result["analysis"]["treeRisk"]
    assert "avgWindSpeed" not in result["analysis"]["stormRisk"]
    assert "hasPanels" not in result["analysis"]["solarRisk"]

def test_risk_level_calculation(analyzer):
    """Test risk level calculation for different values"""
    # Test high risk
    assert analyzer._get_risk_level(75) == "high"
    assert analyzer._get_risk_level(100) == "high"
    
    # Test moderate risk
    assert analyzer._get_risk_level(45) == "moderate"
    assert analyzer._get_risk_level(70) == "moderate"
    
    # Test low risk
    assert analyzer._get_risk_level(25) == "low"
    assert analyzer._get_risk_level(0) == "low"
    
    # Test boundary values
    assert analyzer._get_risk_level(30) == "low"
    assert analyzer._get_risk_level(31) == "moderate"
    assert analyzer._get_risk_level(70) == "moderate"
    assert analyzer._get_risk_level(71) == "high" 