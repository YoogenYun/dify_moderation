import logging
from typing import Optional

from fastapi import FastAPI, HTTPException, Header
from fastapi.responses import JSONResponse

from dify_moderation.config import settings
from dify_moderation.keyword import KeywordManager
from dify_moderation.logging import setup_logging
from dify_moderation.models import (
    ModerationRequest,
    ModerationResponse,
    PingResponse,
    HealthResponse,
    ReloadResponse,
)

# 初始化日志
logger = setup_logging(settings.LOGS_DIR)

# 初始化关键词管理器
keyword_manager = KeywordManager(settings.KEYWORDS_DIR, logger)

# FastAPI 应用
app = FastAPI(
    title="Dify Moderation API",
    description="Dify 敏感内容审计 API 扩展",
    version="1.0.0",
)


def verify_api_key(authorization: Optional[str] = Header(None)) -> None:
    """验证 API Key"""
    if not authorization:
        raise HTTPException(status_code=401, detail="Missing Authorization header")

    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid Authorization format")

    token = authorization[7:]  # 移除 "Bearer " 前缀
    if token != settings.API_KEY:
        raise HTTPException(status_code=403, detail="Invalid API Key")


def log_moderation(
    text: str,
    action: str,
    categories: dict[str, list[str]],
    keywords: list[str],
    app_id: Optional[str] = None,
) -> None:
    """记录审核日志"""
    category_str = ", ".join(f"{k}({len(v)})" for k, v in categories.items())
    log_msg = f'action="{action}" categories="{category_str}" text="{text[:100]}" keywords={keywords}'
    if app_id:
        log_msg = f'app_id="{app_id}" {log_msg}'
    logger.info(log_msg)


@app.post("/", response_model=ModerationResponse | PingResponse)
async def moderation(request: ModerationRequest, authorization: Optional[str] = Header(None)):
    """
    Dify API 扩展主端点
    """
    # 验证 API Key
    verify_api_key(authorization)

    point = request.point
    params = request.params

    # Ping 校验
    if point == "ping":
        return {"result": "pong"}

    # 敏感内容审核
    if point == "moderation":
        # 提取待审核文本
        text = ""
        if "inputs" in params and isinstance(params["inputs"], dict):
            text = params["inputs"].get("text", "")
        if "query" in params:
            text = params.get("query", text)
        if "text" in params:
            text = params.get("text", text)

        # 执行检测
        keywords, categories = keyword_manager.check(text)

        # 获取应用 ID（如果有）
        app_id = params.get("app_id")

        # 记录日志
        action = "BLOCK" if keywords else "PASS"
        log_moderation(text, action, categories, keywords, app_id)

        # 构建响应
        if action == "PASS":
            return ModerationResponse(
                suggested_action="PASS",
                feedback="内容审核通过",
                keywords=[],
            )
        else:
            # 构建反馈信息
            category_names = list(categories.keys())
            feedback = f"检测到敏感词: {', '.join(keywords)} (类别: {', '.join(category_names)})"
            return ModerationResponse(
                suggested_action="BLOCK",
                feedback=feedback,
                keywords=keywords,
            )

    # 不支持的扩展点
    raise HTTPException(status_code=400, detail=f"Unsupported point: {point}")


@app.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    """健康检查端点"""
    return HealthResponse(
        status="ok",
        keywords_loaded=keyword_manager.count(),
    )


@app.post("/reload", response_model=ReloadResponse)
async def reload() -> ReloadResponse:
    """重新加载敏感词库"""
    keyword_manager.reload()
    return ReloadResponse(
        status="reloaded",
        keywords_loaded=keyword_manager.count(),
    )
