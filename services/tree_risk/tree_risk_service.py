from typing import Dict, Any
from .tree_risk_prototype.tree_app import risk_score, _pdok, _coords
import logging

logger = logging.getLogger(__name__)

class TreeRiskService:
    def calculate_risk(self, postcode: str, house_number: int) -> Dict[str, Any]:
        """
        Calculate tree risk using existing prototype functionality.
        
        Args:
            postcode (str): Dutch postal code (e.g., "1234AB")
            house_number (int): House number
            
        Returns:
            Dict containing risk assessment
        """
        try:
            # Use existing risk score calculation
            score = risk_score(postcode, house_number)
            
            # Get coordinates using existing PDOK functionality
            docs = _pdok(postcode, house_number)
            coordinates = _coords(docs[0]) if docs else None
            
            # Get tree count from PDOK response
            tree_count = len([doc for doc in docs if doc.get("type") == "tree"]) if docs else 0
            
            return {
                "success": True,
                "analysis": {
                    "risk_score": score,
                    "coordinates": coordinates,
                    "tree_count": tree_count
                }
            }
            
        except Exception as e:
            logger.exception("Error in tree risk calculation:")
            return {
                "success": False,
                "error": str(e),
                "analysis": {}
            } 