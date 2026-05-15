from fastapi import APIRouter, Query

from app.schemas.common import ApiResponse
from app.schemas.record import AnalysisRecord
from app.services.record_service import record_service


router = APIRouter(prefix="/records", tags=["records"])


@router.get("", response_model=ApiResponse[list[AnalysisRecord]])
def list_records(patient_name: str | None = Query(default=None)):
    records = record_service.list_records(patient_name=patient_name)
    return ApiResponse(success=True, message="查询成功", data=records)

