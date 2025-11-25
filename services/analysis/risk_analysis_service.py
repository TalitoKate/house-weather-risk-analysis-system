from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)

class RiskAnalysisService:
    def calculate_overall_risk(self, risk_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calculate overall risk based on collected data from all services.
        
        Args:
            risk_data (Dict): Raw risk data collected by the orchestrator
            
        Returns:
            Dict containing analyzed risk assessment
        """
        try:
            if not isinstance(risk_data, dict) or "data" not in risk_data:
                return { "success": False, "error": "Invalid risk data provided" }
                
            data = risk_data["data"]["data"]
            
            tree_risk = data.get("tree_risk", {})
            storm_risk = data.get("storm_risk", {})
            solar_risk = data.get("solar_risk", {})
            tree_value = tree_risk.get("value", 0)
            storm_value = storm_risk.get("value", 0)
            solar_value = solar_risk.get("value", 0)
            
            values = [tree_value, storm_value, solar_value]
            overall_risk = round(sum(values) / len(values), 1)

            return {
                "success": True,
                "analysis": {
                    "treeRisk": {
                        "value": tree_value,
                        "level": self._get_risk_level(tree_value),
                        "coordinates": tree_risk.get("coordinates", None)
                    },
                    "stormRisk": {
                        "value": storm_value,
                        "level": self._get_risk_level(storm_value),
                        "coordinates": storm_risk.get("coordinates", None)
                    },
                    "solarRisk": {
                        "value": solar_value,
                        "level": self._get_risk_level(solar_value),
                        "coordinates": solar_risk.get("coordinates", None)
                    },
                    "overallRisk": {
                        "value": overall_risk,
                        "level": self._get_risk_level(overall_risk)
                    },
                    "metadata": data.get("metadata", {})
                }
            }
            
        except Exception as e:
            logger.exception("Error in risk analysis:")
            return {
                "success": False,
                "error": str(e),
                "analysis": None
            }
    
    def _get_risk_level(self, value: float) -> str:
        """Convert numeric risk value to risk level"""
        if value > 70:
            return "high"
        elif value > 30:
            return "moderate"
        return "low" 