from database import EnvironmentalRisk
from services.db_service import DatabaseService


class EnvironmentalRiskService(DatabaseService):
    """Service for environmental risk operations"""

    def __init__(self):
        super().__init__(EnvironmentalRisk)

    def get_by_house(self, house_id, page=1, page_size=10, sort=None):
        """Get environmental risks for a specific house"""
        return self.get_by_reference("house", house_id, page, page_size, sort)
