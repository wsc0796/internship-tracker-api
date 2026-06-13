import hashlib
import time

from src.repositories.ai_call_log_repo import AiCallLogRepository


class AiCallLogService:
    def __init__(self, repository: AiCallLogRepository) -> None:
        self.repository = repository

    def record_call(
        self,
        *,
        provider: str,
        model: str,
        request_type: str,
        prompt: str,
        input_summary: str,
        output_text: str,
        latency_ms: int,
        success: bool,
        error_message: str | None = None,
    ) -> None:
        prompt_hash = hashlib.sha256(prompt.encode()).hexdigest()
        self.repository.create(
            {
                "provider": provider,
                "model": model,
                "request_type": request_type,
                "prompt_hash": prompt_hash,
                "input_summary": input_summary[:200],
                "output_summary": output_text[:200] if output_text else "",
                "latency_ms": latency_ms,
                "success": success,
                "error_message": error_message[:500] if error_message else None,
            }
        )

    @staticmethod
    def current_time_ms() -> int:
        return int(time.time() * 1000)
