import requests
import os
from dotenv import load_dotenv
import logging
import re

logger = logging.getLogger(__name__)

load_dotenv()

class AddressService:
    def __init__(self):
        self.api_key = os.getenv("PDOK_API_KEY")
        self.base_url = "https://api.pdok.nl/bzk/locatieserver/search/v3_1/free"

    def validate_address_format(self, street_number, city, postcode):
        """
        Validate address format and return (is_valid, message)
        """
        try:
            # Check for empty components
            if not all([street_number, city, postcode]):
                return False, "⚠️ Please enter all address components"

            # Validate postcode format (4 digits + 2 letters)
            if not re.match(r"^\d{4}[A-Z]{2}$", postcode.upper()):
                return False, "⚠️ Invalid postcode format. Please use format: 1234AB"

            # Ensure street number contains at least one digit
            if not any(char.isdigit() for char in street_number):
                return False, "⚠️ Invalid street number format"

            return True, "✅ Address format valid"

        except Exception as e:
            logger.error(f"Error validating address format: {str(e)}")
            return False, "⚠️ Invalid address format"

    def validate_address(self, street_number, city, postcode):
        """
        Validate a Dutch address using both PDOK API and local postcodes database
        Returns a tuple of (is_valid, coordinates, message)
        """
        try:
            # First validate the address format
            format_valid, format_message = self.validate_address_format(
                street_number, city, postcode
            )
            if not format_valid:
                return {
                    "success": False,
                    "message": format_message,
                    "coordinates": None,
                }

            # Extract house number if it exists
            house_number = None
            street_name = street_number
            house_match = re.search(r"\s+(\d+[A-Za-z]?)$", street_name)
            if house_match:
                house_number = int("".join(filter(str.isdigit, house_match.group(1))))
                street_name = street_name[: house_match.start()].strip()

            # Try PDOK API
            pdok_result = self._validate_with_pdok(street_number, city, postcode)

            if pdok_result["success"]:
                return {
                    "success": True,
                    "message": "✅ Address validated with PDOK API",
                    "coordinates": pdok_result["coordinates"],
                }
            else:
                return {
                    "success": False,
                    "message": pdok_result["message"],
                    "coordinates": None,
                }

        except Exception as e:
            logger.error(f"Error validating address: {str(e)}")
            return {
                "success": False,
                "message": "⚠️ Unexpected error during validation",
                "coordinates": None,
            }

    def _validate_with_pdok(self, street_number, city, postcode):
        """Internal method to validate address using PDOK API"""
        try:
            query = f"{street_number}, {city}, {postcode}"
            params = {
                "q": query,
                "fl": "id,weergavenaam,centroide_ll",
                "rows": 1,
                "wt": "json",
            }

            if self.api_key:
                params["key"] = self.api_key

            response = requests.get(self.base_url, params=params)
            response.raise_for_status()
            data = response.json()

            if not data.get("response", {}).get("docs"):
                return {
                    "success": False,
                    "message": "Address not found in PDOK",
                    "coordinates": None,
                }

            result = data["response"]["docs"][0]
            coordinates_str = result.get("centroide_ll", "")

            # Clean and parse coordinates
            try:
                # Handles "POINT(lon lat)" and "(lon lat)" formats
                cleaned_coords = (
                    coordinates_str.replace("POINT", "").strip("()").split()
                )

                if len(cleaned_coords) != 2:
                    raise ValueError("Invalid coordinate format")

                lon = float(cleaned_coords[0])
                lat = float(cleaned_coords[1])

                return {
                    "success": True,
                    "message": "Address validated with PDOK",
                    "coordinates": {"lat": lat, "lon": lon},
                }
            except (ValueError, IndexError) as e:
                logger.error(f"Error parsing coordinates '{coordinates_str}': {str(e)}")
                return {
                    "success": False,
                    "message": "Could not determine coordinates from PDOK",
                    "coordinates": None,
                }

        except requests.exceptions.RequestException as e:
            logger.error(f"PDOK API error: {str(e)}")
            return {
                "success": False,
                "message": f"PDOK API error: {str(e)}",
                "coordinates": None,
            }
        except Exception as e:
            logger.error(f"Unexpected PDOK error: {str(e)}")
            return {
                "success": False,
                "message": f"Unexpected PDOK error: {str(e)}",
                "coordinates": None,
            }
