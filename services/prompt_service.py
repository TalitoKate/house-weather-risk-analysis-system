from typing import Dict, Any


class PromptService:
    """Service for prompt operations"""

    def __init__(self):
        # We'll use a simple in-memory storage for now
        # In a real app, this would be stored in a database
        self._current_prompt = "Default analysis prompt"

    def get_prompt(self) -> Dict[str, Any]:
        """Get the current analysis prompt"""
        return {"prompt": self._current_prompt}

    def update_prompt(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Update the analysis prompt"""
        new_prompt = data.get("prompt", "")
        if new_prompt:
            self._current_prompt = new_prompt

        return {"status": "Prompt updated", "prompt": self._current_prompt}
