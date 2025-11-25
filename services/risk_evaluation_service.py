from database import RiskEvaluation
from services.db_service import DatabaseService


class RiskEvaluationService(DatabaseService):
    """Service for risk evaluation operations"""

    def __init__(self):
        super().__init__(RiskEvaluation)

    def get_by_house(self, house_id, page=1, page_size=10, sort=None):
        """Get risk evaluations for a specific house"""
        return self.get_by_reference("house", house_id, page, page_size, sort)
