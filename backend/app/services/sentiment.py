import re
from collections import defaultdict

from snownlp import SnowNLP

from app.models import (
    Message,
    MessageType,
    SentimentByDate,
    SentimentBySender,
    SentimentDistribution,
    SentimentResult,
)

MIN_CONTENT_LENGTH = 2
EMOJI_PATTERN = re.compile(
    r"^[\U0001F300-\U0001FAFF\U00002600-\U000027BF\s]+$"
)


def _score_to_label(score: float) -> str:
    if score < 0.4:
        return "negative"
    if score > 0.6:
        return "positive"
    return "neutral"


def _is_analyzable(message: Message) -> bool:
    if message.msg_type != MessageType.TEXT:
        return False
    content = message.content.strip()
    if len(content) < MIN_CONTENT_LENGTH:
        return False
    if EMOJI_PATTERN.match(content):
        return False
    return True


def analyze_sentiment(messages: list[Message]) -> SentimentResult:
    distribution = SentimentDistribution(negative=0, neutral=0, positive=0)
    sender_scores: dict[str, list[float]] = defaultdict(list)
    date_buckets: dict[str, list[float]] = defaultdict(list)

    analyzed_count = 0
    skipped_count = 0

    for message in messages:
        if not _is_analyzable(message):
            skipped_count += 1
            continue

        score = float(SnowNLP(message.content).sentiments)
        label = _score_to_label(score)
        setattr(distribution, label, getattr(distribution, label) + 1)

        sender_scores[message.sender].append(score)
        date_buckets[message.timestamp.date().isoformat()].append(score)
        analyzed_count += 1

    by_sender = [
        SentimentBySender(
            sender=sender,
            avg_score=round(sum(scores) / len(scores), 3),
            message_count=len(scores),
            label=_score_to_label(sum(scores) / len(scores)),
        )
        for sender, scores in sorted(
            sender_scores.items(), key=lambda item: sum(item[1]) / len(item[1]), reverse=True
        )
    ]

    by_date = []
    for date in sorted(date_buckets):
        scores = date_buckets[date]
        avg = sum(scores) / len(scores)
        labels = [_score_to_label(s) for s in scores]
        by_date.append(
            SentimentByDate(
                date=date,
                avg_score=round(avg, 3),
                negative=labels.count("negative"),
                neutral=labels.count("neutral"),
                positive=labels.count("positive"),
            )
        )

    return SentimentResult(
        distribution=distribution,
        by_sender=by_sender,
        by_date=by_date,
        analyzed_count=analyzed_count,
        skipped_count=skipped_count,
    )
