from typing import Dict, Any
from .solar_panel_prototype.solar_app import (
    solar_panel_detector,
    map_image_fetcher,
    client,
    data_manager,
)
from database import House, HouseRisk
import logging
import base64
import tempfile
import os
from database import SolarPanelData

logger = logging.getLogger(__name__)


class SolarPanelService:
    def analyze_property(self, address: str) -> Dict[str, Any]:
        """
        Analyze property for solar panels using existing prototype functionality.

        Args:
            address (str): Full address (e.g., "1234AB 42")

        Returns:
            Dict containing analysis results
        """
        try:

            parts = address.split()
            if len(parts) != 2:
                raise ValueError("Address must be in format 'postcode housenumber'")

            postcode, house_number = parts

            house = House.objects(postcode=postcode, house_number=house_number).first()
            if not house:
                # Get coordinates using the existing PDOK client
                try:
                    lon, lat = client.geocode_address(address)
                    # Create GeoJSON Point format for geometry field
                    geometry = {"type": "Point", "coordinates": [lon, lat]}
                    house = House(
                        postcode=postcode, house_number=house_number, geometry=geometry
                    ).save()
                except Exception as e:
                    logger.error(
                        f"Failed to get coordinates for address {address}: {str(e)}"
                    )
                    raise ValueError(
                        f"Could not get coordinates for address {address}: {str(e)}"
                    )

            house_risk = HouseRisk.objects(house=house).first()
            if not house_risk:
                house_risk = HouseRisk(house=house).save()

            map_url = client.get_image_url_by_address(address)
            image_binary = map_image_fetcher.fetch_image(address)

            with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as temp_file:
                temp_file.write(image_binary)
                temp_file_path = temp_file.name

            try:

                has_solar_panels = solar_panel_detector.predict(temp_file_path)

                data_manager.store_image(
                    house_risk_id=house_risk.house_risk_id,
                    image_source=map_url,
                    count=1,
                    is_risk_present=has_solar_panels,
                    image_binary=image_binary,
                )

                return {
                    "success": True,
                    "analysis": {
                        "has_solar_panels": has_solar_panels,
                        "confidence": 0.8 if has_solar_panels else 0.9,
                        "image_url": map_url,
                    },
                }

            finally:
                os.unlink(temp_file_path)

        except Exception as e:
            logger.exception("Error in solar panel analysis:")
            return {"success": False, "error": str(e), "analysis": {}}