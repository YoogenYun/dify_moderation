from pydantic import BaseModel


class ModerationRequest(BaseModel):
    point: str
    params: dict


class ModerationResponse(BaseModel):
    ver: str = "1.0"
    suggested_action: str
    feedback: str
    keywords: list[str]


class PingResponse(BaseModel):
    result: str = "pong"


class HealthResponse(BaseModel):
    status: str
    keywords_loaded: int


class ReloadResponse(BaseModel):
    status: str
    keywords_loaded: int
