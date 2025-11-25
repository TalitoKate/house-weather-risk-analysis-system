from database import LightningData
from services.db_service import DatabaseService


class LightningDataService(DatabaseService):
    """Service for lightning data operations"""

    def __init__(self):
        super().__init__(LightningData)
