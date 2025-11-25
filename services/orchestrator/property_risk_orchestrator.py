from typing import Dict, Any
import logging
from ..solar_panel.solar_panel_service import SolarPanelService
from ..tree_risk.tree_risk_service import TreeRiskService
from ..storm_data.storm_risk_service import StormRiskService

logger = logging.getLogger(__name__)


class PropertyRiskOrchestrator:
    def __init__(self):
        self.solar_service = SolarPanelService()
        self.tree_service = TreeRiskService()
        self.storm_service = StormRiskService()

    def collect_risk_data(self, postcode: str, house_number: int) -> Dict[str, Any]:
        """
        Collect risk data from all prototype services.

        Args:
            postcode (str): Dutch postal code (e.g., "1234AB")
            house_number (int): House number

        Returns:
            Dict containing raw data from all services
        """
        try:
            solar_result = self.solar_service.analyze_property(
                f"{postcode} {house_number}"
            )
            if not solar_result["success"]:
                return {
                    "success": False,
                    "error": solar_result.get("error", ""),
                    "data": None,
                }
            storm_result = self.storm_service.calculate_risk(postcode)
            if not storm_result["success"]:
                return {
                    "success": False,
                    "error": storm_result.get("error", ""),
                    "data": None,
                }
            tree_result = self.tree_service.calculate_risk(postcode, house_number)
            if not tree_result["success"]:
                return {
                    "success": False,
                    "error": tree_result.get("error", ""),
                    "data": None,
                }

            solar_analysis = solar_result.get("analysis", {})
            tree_analysis = tree_result.get("analysis", {})
            storm_analysis = storm_result.get("analysis", {})

            tree_score = tree_analysis.get("risk_score", 0)
            storm_score = storm_analysis.get("risk_score", 0)
            solar_score = 20 if solar_analysis.get("has_solar_panels", False) else 0
            
            # Calculate overall risk score (weighted average)
            # Weights: tree (40%), storm (40%), solar (20%)
            overall_score = 0.4 * tree_score + 0.4 * storm_score + 0.2 * solar_score
            
            logger.debug(f"Risk Scores - Postcode: {postcode}")
            logger.debug(f"Tree Risk: {tree_score}")
            logger.debug(f"Storm Risk: {storm_score}")
            logger.debug(f"Solar Risk: {solar_score}")
            logger.debug(f"Overall Risk: {overall_score}")
            
            data = {
                "data": {
                    "overall_risk": overall_score,
                    "tree_risk": {
                        "value": tree_score,
                        "tree_count": tree_analysis.get("tree_count"),
                        "coordinates": tree_analysis.get("coordinates"),
                    },
                    "storm_risk": {
                        "value": storm_score,
                        "avg_wind_speed": storm_analysis.get("avg_wind_speed", 0.0),
                        "coordinates": storm_analysis.get("coordinates"),
                    },
                    "solar_risk": {
                        "value": solar_score,
                        "has_panels": solar_analysis.get("has_solar_panels", False),
                        "confidence": solar_analysis.get("confidence", 0.0),
                    },
                    "metadata": {"postcode": postcode, "house_number": house_number},
                }
            }
            return {"success": True, "data": data}

        except Exception as e:
            logger.exception("Error collecting risk data:")
            return {"success": False, "error": str(e), "data": None}
