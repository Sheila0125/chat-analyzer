from datetime import datetime

from openai import OpenAI

from app.config import get_settings
from app.models import Message, MessageType

CHUNK_CHAR_LIMIT = 4000


def _filter_messages(
    messages: list[Message],
    start_date: str | None,
    end_date: str | None,
) -> list[Message]:
    filtered = [m for m in messages if m.msg_type == MessageType.TEXT and m.content.strip()]
    if start_date:
        start = datetime.fromisoformat(start_date)
        filtered = [m for m in filtered if m.timestamp >= start]
    if end_date:
        end = datetime.fromisoformat(end_date)
        filtered = [m for m in filtered if m.timestamp <= end]
    return filtered


def _format_messages(messages: list[Message]) -> str:
    lines = []
    for message in messages:
        ts = message.timestamp.strftime("%Y-%m-%d %H:%M")
        lines.append(f"[{ts}] {message.sender}: {message.content}")
    return "\n".join(lines)


def _chunk_text(text: str, limit: int = CHUNK_CHAR_LIMIT) -> list[str]:
    if len(text) <= limit:
        return [text]

    chunks: list[str] = []
    current: list[str] = []
    current_len = 0

    for line in text.splitlines():
        line_len = len(line) + 1
        if current and current_len + line_len > limit:
            chunks.append("\n".join(current))
            current = [line]
            current_len = line_len
        else:
            current.append(line)
            current_len += line_len

    if current:
        chunks.append("\n".join(current))

    return chunks


def _build_client() -> OpenAI:
    settings = get_settings()
    if not settings["llm_api_key"]:
        raise ValueError("未配置 LLM_API_KEY，请在 backend/.env 中设置")

    return OpenAI(
        api_key=settings["llm_api_key"],
        base_url=settings["llm_base_url"],
    )


def _chat(client: OpenAI, system: str, user: str) -> str:
    settings = get_settings()
    response = client.chat.completions.create(
        model=settings["llm_model"],
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        temperature=0.3,
    )
    return (response.choices[0].message.content or "").strip()


def generate_summary(
    messages: list[Message],
    style: str = "brief",
    start_date: str | None = None,
    end_date: str | None = None,
) -> tuple[str, int]:
    filtered = _filter_messages(messages, start_date, end_date)
    if not filtered:
        raise ValueError("没有可用于总结的文字消息")

    participants = sorted({m.sender for m in filtered})
    time_start = min(m.timestamp for m in filtered).strftime("%Y-%m-%d")
    time_end = max(m.timestamp for m in filtered).strftime("%Y-%m-%d")
    transcript = _format_messages(filtered)
    chunks = _chunk_text(transcript)

    style_hint = "简洁" if style == "brief" else "详细"
    client = _build_client()

    if len(chunks) == 1:
        system = (
            f"你是聊天记录分析助手。请用中文生成{style_hint}摘要，"
            "包含主要话题、关键事件、情感氛围和值得注意的细节。"
        )
        user = (
            f"参与人: {', '.join(participants)}\n"
            f"时间范围: {time_start} ~ {time_end}\n"
            f"消息数: {len(filtered)}\n\n"
            f"聊天记录:\n{chunks[0]}"
        )
        return _chat(client, system, user), 1

    partial_summaries: list[str] = []
    for index, chunk in enumerate(chunks, start=1):
        system = "你是聊天记录分析助手。请用中文总结这段对话片段的要点。"
        user = f"片段 {index}/{len(chunks)}:\n{chunk}"
        partial_summaries.append(_chat(client, system, user))

    merge_system = (
        f"你是聊天记录分析助手。以下是分段摘要，请合并为一份{style_hint}的中文总摘要，"
        "避免重复，突出主题、人物关系和重要结论。"
    )
    merge_user = (
        f"参与人: {', '.join(participants)}\n"
        f"时间范围: {time_start} ~ {time_end}\n"
        f"消息数: {len(filtered)}\n\n"
        "分段摘要:\n"
        + "\n\n---\n\n".join(partial_summaries)
    )
    return _chat(client, merge_system, merge_user), len(chunks)
