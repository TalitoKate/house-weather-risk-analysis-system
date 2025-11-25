from database import House
from services.db_service import DatabaseService


class HouseService(DatabaseService):
    """Service for house-related operations"""

    def __init__(self):
        super().__init__(House)
