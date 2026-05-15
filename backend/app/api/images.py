from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from app.schemas.common import ApiResponse
from app.schemas.image import ImageAnalysisResult
from app.services.mock_ai_service import mock_ai_service
from app.services.real_ai_service import real_ai_service
from app.core.config import settings


router = APIRouter(prefix="/images", tags=["images"])


@router.post("/analyze", response_model=ApiResponse[ImageAnalysisResult])
async def analyze_image(
    patient_id: int = Form(...),
    patient_no: str = Form(default=""),
    patient_name: str = Form(default=""),
    gender: str = Form(default=""),
    age: int | None = Form(default=None),
    clinical_info: str = Form(default=""),
    file: UploadFile = File(...),
):
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="请上传图片文件")

    try:
        if settings.ai_mode == "real":
            analysis = await real_ai_service.analyze(file=file, patient_id=patient_id)
        else:
            analysis = await mock_ai_service.analyze(file=file, patient_id=patient_id)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc

    from app.services.record_service import record_service

    record_service.save_analysis_record(
        record_id=analysis.record_id,
        patient_id=patient_id,
        patient_no=patient_no,
        patient_name=patient_name,
        gender=gender,
        age=age,
        result=analysis.result,
        confidence=analysis.confidence,
        image_url=analysis.image_url,
        heatmap_url=analysis.heatmap_url,
        report=analysis.report,
    )

    return ApiResponse(
        success=True,
        message="分析完成",
        data=ImageAnalysisResult(
            record_id=analysis.record_id,
            patient_id=patient_id,
            result=analysis.result,
            confidence=analysis.confidence,
            image_url=analysis.image_url,
            heatmap_url=analysis.heatmap_url,
            report=analysis.report,
            model_name=getattr(analysis, "model_name", "模拟 AI 分析"),
            analysis_mode=getattr(analysis, "analysis_mode", settings.ai_mode),
        ),
    )
