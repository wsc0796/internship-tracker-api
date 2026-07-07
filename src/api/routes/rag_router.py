from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from src.ai.llm_client import LLMNotConfiguredError
from src.api.dependencies import get_rag_service
from src.rag.rag_service import RagService

router = APIRouter(prefix="/rag", tags=["rag"])


@router.post("/answer")
def answer_question(
    body: dict,
    service: Annotated[RagService, Depends(get_rag_service)],
) -> dict:
    question = body.get("question", "")
    if not question.strip():
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="question is required",
        )
    try:
        return service.answer(question.strip())
    except LLMNotConfiguredError:
        raise
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="AI 服务暂时不可用",
        )
