from typing import Dict, Any, Optional


class FrontendService:
    """Service for frontend operations"""

    def __init__(self):
        pass

    def get_home_page_data(self) -> Dict[str, Any]:
        """Get data for the home page"""
        return {
            "title": "Home Page",
            "description": "Welcome to the Analysis Application",
        }

    def get_analyze_page_data(self, address: str) -> Dict[str, Any]:
        """Get data for the analysis page"""
        return {
            "title": "Analysis Page",
            "description": "Analysis results",
            "address": address,
        }
