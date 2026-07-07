from typing import Annotated

from fastapi import APIRouter, Depends

from src.api.dependencies import get_jd_analysis_service
from src.schemas.jd_analysis import JDAnalysisRequest, JDAnalysisResponse
from src.services.jd_analysis import JDAnalysisService

router = APIRouter(prefix="/jd-analysis", tags=["jd-analysis"])


@router.post("/analyze", response_model=JDAnalysisResponse)
def analyze_jd(
    data: JDAnalysisRequest,
    service: Annotated[JDAnalysisService, Depends(get_jd_analysis_service)],
) -> JDAnalysisResponse:
    return service.analyze(data)
