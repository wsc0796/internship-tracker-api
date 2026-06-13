from __future__ import annotations

from typing import Protocol

from sqlalchemy.orm import Session

from src.models.knowledge_document import KnowledgeDocument
from src.schemas.knowledge_document import (
    KnowledgeDocumentCreate,
    KnowledgeDocumentResponse,
)


class KnowledgeDocumentRepository(Protocol):
    def create(self, data: KnowledgeDocumentCreate) -> KnowledgeDocumentResponse:
        ...

    def list(
        self,
        source_type: str | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> list[KnowledgeDocumentResponse]:
        ...

    def get(self, doc_id: int) -> KnowledgeDocumentResponse | None:
        ...

    def delete(self, doc_id: int) -> bool:
        ...

    def get_all_for_search(self) -> list[KnowledgeDocumentResponse]:
        ...


class SqlAlchemyKnowledgeDocumentRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(
        self, data: KnowledgeDocumentCreate
    ) -> KnowledgeDocumentResponse:
        doc = KnowledgeDocument(**data.model_dump())
        self.db.add(doc)
        self.db.commit()
        self.db.refresh(doc)
        return KnowledgeDocumentResponse.model_validate(doc)

    def list(
        self,
        source_type: str | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> list[KnowledgeDocumentResponse]:
        q = self.db.query(KnowledgeDocument).order_by(KnowledgeDocument.id)
        if source_type is not None:
            q = q.filter(KnowledgeDocument.source_type == source_type)
        docs = q.offset(offset).limit(limit).all()
        return [KnowledgeDocumentResponse.model_validate(d) for d in docs]

    def get(self, doc_id: int) -> KnowledgeDocumentResponse | None:
        doc = self.db.get(KnowledgeDocument, doc_id)
        if doc is None:
            return None
        return KnowledgeDocumentResponse.model_validate(doc)

    def delete(self, doc_id: int) -> bool:
        doc = self.db.get(KnowledgeDocument, doc_id)
        if doc is None:
            return False
        self.db.delete(doc)
        self.db.commit()
        return True

    def get_all_for_search(self) -> list[KnowledgeDocumentResponse]:
        docs = self.db.query(KnowledgeDocument).all()
        return [KnowledgeDocumentResponse.model_validate(d) for d in docs]
