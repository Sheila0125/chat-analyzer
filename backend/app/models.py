from datetime import datetime
from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field


class MessageType(str, Enum):
    TEXT = "text"
    SYSTEM = "system"
    MEDIA = "media"


class Message(BaseModel):
    timestamp: datetime
    sender: str
    content: str
    msg_type: MessageType = MessageType.TEXT


class ParseError(BaseModel):
    line_number: int
    line_content: str
    message: str


class ParseResult(BaseModel):
    messages: list[Message]
    errors: list[ParseError] = Field(default_factory=list)


class StatsResult(BaseModel):
    total_messages: int
    text_messages: int
    participant_count: int
    participants: list[str]
    sender_rankings: list[dict[str, int | str]]
    messages_by_date: list[dict[str, int | str]]
    messages_by_hour: list[dict[str, int | str]]
    time_range: dict[str, str | None]


class SentimentDistribution(BaseModel):
    negative: int
    neutral: int
    positive: int


class SentimentBySender(BaseModel):
    sender: str
    avg_score: float
    message_count: int
    label: str


class SentimentByDate(BaseModel):
    date: str
    avg_score: float
    negative: int
    neutral: int
    positive: int


class SentimentResult(BaseModel):
    distribution: SentimentDistribution
    by_sender: list[SentimentBySender]
    by_date: list[SentimentByDate]
    analyzed_count: int
    skipped_count: int


class AnalyzeResponse(BaseModel):
    stats: StatsResult
    sentiment: SentimentResult
    message_count: int
    messages: list[Message]
    parse_errors: list[ParseError] = Field(default_factory=list)


class SummaryRequest(BaseModel):
    messages: list[Message]
    style: Literal["brief", "detailed"] = "brief"
    start_date: str | None = None
    end_date: str | None = None


class SummaryResponse(BaseModel):
    summary: str
    chunks_processed: int
