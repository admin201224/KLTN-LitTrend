from abc import ABC, abstractmethod
from typing import Any, Dict

class MockDataProvider(ABC):
    """
    Abstract Base Class for Mock Data Providers.
    Ensures that agents have a reliable fallback mechanism during demo or when APIs fail.
    """
    @abstractmethod
    def get_fallback(self, context: Dict[str, Any] = None) -> Any:
        """
        Returns mock data tailored for the agent.
        """
        pass
