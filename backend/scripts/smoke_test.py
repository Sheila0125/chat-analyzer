#!/usr/bin/env python3
"""Quick smoke test for parser, stats, and sentiment."""

from pathlib import Path

from app.parsers.wechat_txt import WeChatTxtParser
from app.services.sentiment import analyze_sentiment
from app.services.stats import compute_stats

SAMPLE = Path(__file__).resolve().parent.parent / "samples" / "wechat_sample.txt"


def main() -> None:
    text = SAMPLE.read_text(encoding="utf-8")
    result = WeChatTxtParser().parse(text)
    assert result.messages, "Expected messages from sample file"

    stats = compute_stats(result.messages)
    sentiment = analyze_sentiment(result.messages)

    print(f"Messages: {len(result.messages)}")
    print(f"Participants: {stats.participant_count}")
    print(f"Sentiment analyzed: {sentiment.analyzed_count}")
    print("OK")


if __name__ == "__main__":
    main()
