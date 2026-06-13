from src.repositories.knowledge_repo import KnowledgeDocumentRepository
from src.schemas.knowledge_document import (
    KnowledgeDocumentCreate,
    KnowledgeDocumentResponse,
)


class KnowledgeDocumentNotFoundError(Exception):
    def __init__(self, doc_id: int) -> None:
        self.doc_id = doc_id
        super().__init__(f"Knowledge document with id {doc_id} was not found")


class KnowledgeService:
    def __init__(self, repository: KnowledgeDocumentRepository) -> None:
        self.repository = repository

    def create(self, data: KnowledgeDocumentCreate) -> KnowledgeDocumentResponse:
        return self.repository.create(data)

    def list(
        self, source_type: str | None = None, limit: int = 20, offset: int = 0
    ) -> list[KnowledgeDocumentResponse]:
        return self.repository.list(
            source_type=source_type, limit=limit, offset=offset
        )

    def get(self, doc_id: int) -> KnowledgeDocumentResponse:
        doc = self.repository.get(doc_id)
        if doc is None:
            raise KnowledgeDocumentNotFoundError(doc_id)
        return doc

    def delete(self, doc_id: int) -> None:
        deleted = self.repository.delete(doc_id)
        if not deleted:
            raise KnowledgeDocumentNotFoundError(doc_id)
