from abc import ABC, abstractmethod
from typing import TypedDict


class TicketPayload(TypedDict):
    summary: str
    details: str
    category: str


class ERPClient(ABC):
    @abstractmethod
    def create_ticket(self, payload: TicketPayload) -> str:
        """Create a ticket in the ERP system and return its ticket id."""
