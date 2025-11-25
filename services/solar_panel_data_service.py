import base64, re, binascii
from typing import Dict, Any

from database import SolarPanelData
from services.db_service import DatabaseService     


class SolarPanelDataService(DatabaseService):
    def __init__(self):
        super().__init__(SolarPanelData)

    def _decode_image(self, data: Dict[str, Any]) -> None:
        raw = data.get("image_binary")
        if not isinstance(raw, str):
            return      


        if raw.startswith("data:"):
            raw = raw.split(",", 1)[1]


        raw = re.sub(r"\s+", "", raw)

        raw += "=" * (-len(raw) % 4)

        for decoder in (base64.b64decode, base64.urlsafe_b64decode):
            try:
                data["image_binary"] = decoder(raw)
                return               
            except binascii.Error:
                pass                 

        raise ValueError("image_binary is not valid Base-64 (even URL-safe)")

    def create(self, data: Dict[str, Any]):
        self._decode_image(data)
        return super().create(data)

    def update(self, id: str, data: Dict[str, Any]):
        self._decode_image(data)
        return super().update(id, data)
