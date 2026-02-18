from abc import ABC, abstractmethod
from typing import List, Dict, Any

class Ingestor(ABC):
    """
    Abstract base class for all data ingestors.
    """

    @abstractmethod
    def fetch(self) -> List[Dict[str, Any]]:
        """
        Fetches data from the source and returns a list of raw data dictionaries.
        """
        pass

    @abstractmethod
    def normalize(self, data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Normalizes the raw data into a standard format.
        Standard format should include:
        - title: str
        - summary: str
        - url: str
        - date: str (ISO format)
        - source: str
        """
        pass
