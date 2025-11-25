from typing import Dict, Any
from .storm_data_prototype.weather_logic import (
    get_coordinates_from_postcode,
    fetch_avg_wind_from_open_meteo,
    calculate_risk_score,
    save_storm_data
)
from database import House, HouseRisk
import logging

logger = logging.getLogger(__name__)

class StormRiskService:
    def calculate_risk(self, postcode: str) -> Dict[str, Any]:
        """
        Calculate storm risk using existing prototype functionality.
        
        Args:
            postcode (str): Dutch postal code (e.g., "1234AB")
            
        Returns:
            Dict containing risk assessment
        """
        try:
            logger.info(f"Starting storm risk calculation for postcode: {postcode}")
            
            # Get coordinates using existing function
            lat, lon = get_coordinates_from_postcode(postcode)
            if not lat or not lon:
                logger.error(f"Failed to get coordinates for postcode {postcode}")
                return {
                    "success": False,
                    "error": "Failed to get coordinates",
                    "analysis": {
                        "risk_score": 0,
                        "coordinates": None,
                        "avg_wind_speed": 0
                    }
                }
            logger.debug(f"Got coordinates for postcode {postcode}: lat={lat}, lon={lon}")
            
            # Get average wind speed using existing function
            try:
                avg_wind = fetch_avg_wind_from_open_meteo(lat, lon)
                logger.debug(f"Got average wind speed: {avg_wind}")
            except Exception as e:
                logger.error(f"Failed to fetch wind data: {str(e)}")
                return {
                    "success": False,
                    "error": str(e),
                    "analysis": {}
                }
            
            # Calculate risk score using existing function
            risk_score_value = calculate_risk_score(avg_wind)
            logger.debug(f"Calculated storm risk score: {risk_score_value}")
            
            # Get coordinates
            coordinates = (lat, lon)
            
            return {
                "success": True,
                "analysis": {
                    "risk_score": risk_score_value,
                    "coordinates": coordinates,
                    "avg_wind_speed": avg_wind
                }
            }
            
        except Exception as e:
            logger.exception("Error in storm risk calculation:")
            return {
                "success": False,
                "error": str(e),
                "analysis": {
                    "risk_score": 0,
                    "coordinates": None,
                    "avg_wind_speed": 0
                }
            } 