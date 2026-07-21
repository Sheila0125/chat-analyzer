from abc import ABC, abstractmethod

from app.models import Message, ParseResult


class ChatParser(ABC):
    @abstractmethod
    def parse(self, content: str) -> ParseResult:
        """Parse raw chat export content into structured messages."""
