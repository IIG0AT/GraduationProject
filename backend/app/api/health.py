from fastapi import APIRouter

from app.schemas.common import ApiResponse


router = APIRouter(tags=["health"])


@router.get("/health", response_model=ApiResponse[dict[str, str]])
def health_check():
    return ApiResponse(
        success=True,
        message="医学影像 AI 辅助分析后端服务运行中",
        data={"service": "medical-image-ai-assistant-backend"},
    )

