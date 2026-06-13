import json
import time
from typing import Any

from pydantic import BaseModel, Field

from src.ai.llm_client import chat_completion
from src.config import LLM_MODEL
from src.rag.keyword_retriever import retrieve
from src.repositories.knowledge_repo import KnowledgeDocumentRepository
from src.services.ai_call_log_service import AiCallLogService


class RagAnswerResult(BaseModel):
    answer: str
    sources: list[dict] = Field(default_factory=list)


class RagService:
    def __init__(
        self,
        knowledge_repository: KnowledgeDocumentRepository,
        ai_call_log_service: AiCallLogService,
    ) -> None:
        self.knowledge_repository = knowledge_repository
        self.ai_call_log_service = ai_call_log_service

    def answer(self, question: str) -> dict[str, Any]:
        docs = self.knowledge_repository.get_all_for_search()
        doc_dicts = [
            {"id": d.id, "title": d.title, "content": d.content} for d in docs
        ]

        sources = retrieve(question, doc_dicts, top_k=3)

        if not sources:
            return {
                "answer": "未找到相关内容。请先上传相关学习资料，然后再次提问。",
                "sources": [],
            }

        context_parts: list[str] = []
        for s in sources:
            context_parts.append(f"【{s['title']}】{s['snippet']}")
        context = "\n\n".join(context_parts)

        user_prompt = (
            f"请根据以下学习资料回答用户的问题。如果资料不足以回答问题，请如实说明。\n\n"
            f"学习资料：\n{context}\n\n"
            f"用户问题：{question}\n\n"
            f"请返回 JSON：\n"
            f'{{"answer": "你的回答"}}'
        )

        start_ms = int(time.time() * 1000)
        try:
            raw = chat_completion(
                system_prompt="你是一个学习助手。根据提供的资料回答问题。只返回 JSON，不要 markdown 代码块。",
                user_prompt=user_prompt,
            )
            latency_ms = int(time.time() * 1000) - start_ms
            result = json.loads(raw)
            answer_text = result.get("answer", "")

            self.ai_call_log_service.record_call(
                provider="deepseek",
                model=LLM_MODEL,
                request_type="rag_answer",
                prompt=user_prompt,
                input_summary=f"question={question[:100]}, sources={len(sources)}",
                output_text=answer_text,
                latency_ms=latency_ms,
                success=True,
            )

            return {
                "answer": answer_text,
                "sources": [
                    {
                        "document_id": s["document_id"],
                        "title": s["title"],
                        "snippet": s["snippet"],
                        "score": s["score"],
                    }
                    for s in sources
                ],
            }
        except Exception as exc:
            latency_ms = int(time.time() * 1000) - start_ms
            self.ai_call_log_service.record_call(
                provider="deepseek",
                model=LLM_MODEL,
                request_type="rag_answer",
                prompt=user_prompt,
                input_summary=f"question={question[:100]}",
                output_text="",
                latency_ms=latency_ms,
                success=False,
                error_message=str(exc)[:500],
            )
            raise
