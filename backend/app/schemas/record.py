from pydantic import BaseModel, Field


class AnalysisRecord(BaseModel):
    record_id: int
    patient_id: int
    patient_no: str = ""
    patient_name: str
    gender: str = ""
    age: int | None = None
    result: str
    confidence: float = Field(ge=0, le=1)
    image_url: str
    heatmap_url: str
    report: str
    created_at: str

