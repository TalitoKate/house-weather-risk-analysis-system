from database import StormData
from services.db_service import DatabaseService


class StormDataService(DatabaseService):
    """Service for storm data operations"""

    def __init__(self):
        super().__init__(StormData)
