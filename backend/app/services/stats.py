from collections import Counter, defaultdict

from app.models import Message, MessageType, StatsResult


def compute_stats(messages: list[Message], top_n: int = 10) -> StatsResult:
    text_messages = [m for m in messages if m.msg_type == MessageType.TEXT]
    participants = sorted({m.sender for m in messages if m.sender})

    sender_counts = Counter(m.sender for m in messages)
    sender_rankings = [
        {"sender": sender, "count": count}
        for sender, count in sender_counts.most_common(top_n)
    ]

    by_date: dict[str, int] = defaultdict(int)
    by_hour: dict[int, int] = defaultdict(int)
    for message in messages:
        by_date[message.timestamp.date().isoformat()] += 1
        by_hour[message.timestamp.hour] += 1

    messages_by_date = [
        {"date": date, "count": count}
        for date, count in sorted(by_date.items())
    ]
    messages_by_hour = [
        {"hour": hour, "count": by_hour[hour]}
        for hour in range(24)
    ]

    if messages:
        start = min(m.timestamp for m in messages)
        end = max(m.timestamp for m in messages)
        time_range = {"start": start.isoformat(), "end": end.isoformat()}
    else:
        time_range = {"start": None, "end": None}

    return StatsResult(
        total_messages=len(messages),
        text_messages=len(text_messages),
        participant_count=len(participants),
        participants=participants,
        sender_rankings=sender_rankings,
        messages_by_date=messages_by_date,
        messages_by_hour=messages_by_hour,
        time_range=time_range,
    )
