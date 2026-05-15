from pydantic import BaseModel, Field


class ImageAnalysisResult(BaseModel):
    record_id: int
    patient_id: int
    result: str
    confidence: float = Field(ge=0, le=1)
    image_url: str
    heatmap_url: str
    report: str
    model_name: str = "模拟 AI 分析"
    analysis_mode: str = "mock"
