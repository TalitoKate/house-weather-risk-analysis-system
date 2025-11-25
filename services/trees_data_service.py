from database import TreesData
from services.db_service import DatabaseService


class TreesDataService(DatabaseService):
    """Service for trees data operations"""

    def __init__(self):
        super().__init__(TreesData)
