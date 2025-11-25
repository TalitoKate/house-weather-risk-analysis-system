from database import HouseRisk
from services.db_service import DatabaseService


class HouseRiskService(DatabaseService):
    """Service for house risk operations"""

    def __init__(self):
        super().__init__(HouseRisk)

    def get_by_house(self, house_id, page=1, page_size=10, sort=None):
        """Get house risks for a specific house"""
        return self.get_by_reference("house", house_id, page, page_size, sort)
