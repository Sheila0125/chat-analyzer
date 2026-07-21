import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.models import AnalyzeResponse, Message, SummaryRequest, SummaryResponse
from app.parsers.wechat_txt import WeChatTxtParser
from app.services.sentiment import analyze_sentiment
from app.services.stats import compute_stats
from app.services.summary import generate_summary

app = FastAPI(title="WeChat Chat Analyzer", version="1.0.0")
settings = get_settings()

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings["cors_origins"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

MAX_BYTES = settings["max_upload_size_mb"] * 1024 * 1024
MAX_MESSAGES_RETURN = 2000


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/analyze", response_model=AnalyzeResponse)
async def analyze(file: UploadFile = File(...)) -> AnalyzeResponse:
    if not file.filename:
        raise HTTPException(status_code=400, detail="未提供文件")

    raw = await file.read()
    if len(raw) > MAX_BYTES:
        raise HTTPException(
            status_code=413,
            detail=f"文件过大，最大支持 {settings['max_upload_size_mb']} MB",
        )

    for encoding in ("utf-8", "utf-8-sig", "gbk", "gb18030"):
        try:
            content = raw.decode(encoding)
            break
        except UnicodeDecodeError:
            content = None

    if content is None:
        raise HTTPException(status_code=400, detail="无法识别文件编码，请使用 UTF-8 或 GBK")

    parser = WeChatTxtParser()
    parse_result = parser.parse(content)

    if not parse_result.messages:
        detail = "未能解析任何消息"
        if parse_result.errors:
            first = parse_result.errors[0]
            detail = f"{detail}（第 {first.line_number} 行: {first.message}）"
        raise HTTPException(status_code=422, detail=detail)

    stats = compute_stats(parse_result.messages)
    sentiment = analyze_sentiment(parse_result.messages)

    return AnalyzeResponse(
        stats=stats,
        sentiment=sentiment,
        message_count=len(parse_result.messages),
        messages=parse_result.messages[:MAX_MESSAGES_RETURN],
        parse_errors=parse_result.errors,
    )


@app.post("/api/summary", response_model=SummaryResponse)
def summarize(request: SummaryRequest) -> SummaryResponse:
    try:
        summary, chunks = generate_summary(
            request.messages,
            style=request.style,
            start_date=request.start_date,
            end_date=request.end_date,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"AI 总结失败: {exc}") from exc

    return SummaryResponse(summary=summary, chunks_processed=chunks)
