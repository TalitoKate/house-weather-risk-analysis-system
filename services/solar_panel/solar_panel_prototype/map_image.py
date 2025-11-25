import requests

class MapImageFetcher:
    def __init__(self, api_key):
        self.api_key = api_key
        self.base_url = "https://maps.googleapis.com/maps/api/staticmap"

    def fetch_image(self, address: str) -> bytes:
        params = {
            "center": address,
            "zoom": 20,
            "size": "800x600",
            "maptype": "satellite",
            "format": "jpg",
            "key": self.api_key
        }
        response = requests.get(self.base_url, params=params)
        response.raise_for_status()
        return response.content 