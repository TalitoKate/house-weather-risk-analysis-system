from database import SolarPanelData
from services.db_service import DatabaseService


class SolarPanelService(DatabaseService):
    """Service for solar panel data operations"""

    def __init__(self):
        super().__init__(SolarPanelData)
