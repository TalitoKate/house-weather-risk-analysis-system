import requests


class PDOKClient:
    def __init__(self):
        self.api_url = "https://api.pdok.nl/bzk/locatieserver/search/v3_1/free"

    def geocode_address(self, address):
        params = {
            "q": address,
        }

        response = requests.get(self.api_url, params=params)
        response.raise_for_status()  # Raise an exception for bad responses
        data = response.json()

        data = data["response"]

        # Check if we got any results
        if "docs" not in data or len(data["docs"]) == 0:
            raise ValueError("No results found for this address")

        # Extract coordinates (x, y)
        coords = (
            data["docs"][1]["centroide_ll"]
            .replace("POINT", "")
            .replace("(", "")
            .replace(")", "")
            .split(" ")
        )
        lon = float(coords[0])
        lat = float(coords[1])

        return lon, lat

    def get_image_url_by_address(self, address):
        lon, lat = self.geocode_address(address)

        # Generate PDOK map viewer URL with proper coordinates
        # map_url = f"https://app.pdok.nl/viewer/#x={lon}&y={lat}&z=14.5&background=BRT-A%20standaard&layers=d7a395a2-8673-4794-a5a6-fed6492cd580;Actueel_ortho25IR;_;1"

        map_url = f"https://www.google.com/maps?q={lat},{lon}&z=20&output=embed&t=k"

        return map_url
