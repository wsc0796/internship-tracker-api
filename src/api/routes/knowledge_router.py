from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status

from src.api.dependencies import get_knowledge_service
from src.schemas.knowledge_document import (
    KnowledgeDocumentCreate,
    KnowledgeDocumentResponse,
)
from src.services.knowledge_service import (
    KnowledgeDocumentNotFoundError,
    KnowledgeService,
)

router = APIRouter(prefix="/knowledge/documents", tags=["knowledge"])


@router.post(
    "", response_model=KnowledgeDocumentResponse, status_code=status.HTTP_201_CREATED
)
def create_document(
    data: KnowledgeDocumentCreate,
    service: Annotated[KnowledgeService, Depends(get_knowledge_service)],
) -> KnowledgeDocumentResponse:
    return service.create(data)


@router.get("", response_model=list[KnowledgeDocumentResponse])
def list_documents(
    service: Annotated[KnowledgeService, Depends(get_knowledge_service)],
    source_type: str | None = Query(default=None),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> list[KnowledgeDocumentResponse]:
    return service.list(source_type=source_type, limit=limit, offset=offset)


@router.get("/{document_id}", response_model=KnowledgeDocumentResponse)
def get_document(
    document_id: int,
    service: Annotated[KnowledgeService, Depends(get_knowledge_service)],
) -> KnowledgeDocumentResponse:
    try:
        return service.get(document_id)
    except KnowledgeDocumentNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        ) from error


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(
    document_id: int,
    service: Annotated[KnowledgeService, Depends(get_knowledge_service)],
) -> None:
    try:
        service.delete(document_id)
    except KnowledgeDocumentNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        ) from error
