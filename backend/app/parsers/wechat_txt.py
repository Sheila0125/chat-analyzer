import re
from datetime import datetime

from app.models import Message, MessageType, ParseError, ParseResult
from app.parsers.base import ChatParser

HEADER_PATTERN = re.compile(
    r"^(\d{4}[-/]\d{1,2}[-/]\d{1,2})\s+(\d{1,2}:\d{2}:\d{2})\s+(.+)$"
)
SYSTEM_SENDERS = {"系统消息", "System", "system"}
MEDIA_MARKERS = ("[图片]", "[视频]", "[语音]", "[文件]", "[表情]", "[链接]", "[位置]")


class WeChatTxtParser(ChatParser):
    def parse(self, content: str) -> ParseResult:
        messages: list[Message] = []
        errors: list[ParseError] = []
        lines = content.splitlines()

        current_sender: str | None = None
        current_timestamp: datetime | None = None
        current_content: list[str] = []

        def flush_message() -> None:
            nonlocal current_sender, current_timestamp, current_content
            if current_sender is None or current_timestamp is None:
                return

            text = "\n".join(current_content).strip()
            msg_type = self._classify_message(current_sender, text)
            messages.append(
                Message(
                    timestamp=current_timestamp,
                    sender=current_sender,
                    content=text,
                    msg_type=msg_type,
                )
            )
            current_sender = None
            current_timestamp = None
            current_content = []

        for line_number, raw_line in enumerate(lines, start=1):
            line = raw_line.rstrip("\r")
            if not line.strip():
                continue

            match = HEADER_PATTERN.match(line.strip())
            if match:
                flush_message()
                date_part, time_part, sender = match.groups()
                normalized_date = date_part.replace("/", "-")
                try:
                    current_timestamp = datetime.fromisoformat(
                        f"{normalized_date} {time_part}"
                    )
                except ValueError as exc:
                    errors.append(
                        ParseError(
                            line_number=line_number,
                            line_content=line,
                            message=f"无法解析时间: {exc}",
                        )
                    )
                    current_sender = None
                    current_timestamp = None
                    current_content = []
                    continue

                current_sender = sender.strip()
                current_content = []
                continue

            if current_sender is None:
                errors.append(
                    ParseError(
                        line_number=line_number,
                        line_content=line,
                        message="消息内容出现在发送者行之前，请检查导出格式",
                    )
                )
                continue

            current_content.append(line)

        flush_message()

        if not messages and not errors:
            errors.append(
                ParseError(
                    line_number=1,
                    line_content="",
                    message="未能解析任何消息，请确认文件为微信 txt 导出格式",
                )
            )

        return ParseResult(messages=messages, errors=errors)

    def _classify_message(self, sender: str, content: str) -> MessageType:
        if sender in SYSTEM_SENDERS or content.startswith("你已添加了"):
            return MessageType.SYSTEM
        if not content:
            return MessageType.MEDIA
        if content.startswith(MEDIA_MARKERS):
            return MessageType.MEDIA
        return MessageType.TEXT
