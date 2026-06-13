import json
from pathlib import Path

from src.ai.llm_client import chat_completion
from src.cache.ai_result_cache import get_cached_match, set_cached_match
from src.config import LLM_MODEL
from src.repositories.job import JobRepository
from src.repositories.resume_repo import ResumeRepository
from src.schemas.ai import JobMatchResponse, JobMatchResult
from src.services.ai_call_log_service import AiCallLogService
from src.services.application import JobReferenceNotFoundError
from src.services.resume_service import ResumeNotFoundError

_PROMPT_PATH = Path(__file__).parent.parent / "ai" / "prompts" / "job_match.txt"


def _load_prompt_template() -> str:
    return _PROMPT_PATH.read_text(encoding="utf-8")


class JobMatchingService:
    def __init__(
        self,
        job_repository: JobRepository,
        resume_repository: ResumeRepository,
        ai_call_log_service: AiCallLogService,
    ) -> None:
        self.job_repository = job_repository
        self.resume_repository = resume_repository
        self.ai_call_log_service = ai_call_log_service

    def match(self, job_id: int, resume_id: int) -> JobMatchResponse:
        job = self.job_repository.get(job_id)
        if job is None:
            raise JobReferenceNotFoundError(job_id)

        resume = self.resume_repository.get(resume_id)
        if resume is None:
            raise ResumeNotFoundError(resume_id)

        template = _load_prompt_template()
        user_prompt = template.format(
            jd_text=job.jd_text or "",
            requirements=job.requirements or "",
            resume_text=resume.content or "",
            skills=resume.skills or "",
        )

        cached = get_cached_match(
            model=LLM_MODEL,
            prompt=user_prompt,
            resume_text=resume.content or "",
            job_jd=job.jd_text or "",
            job_requirements=job.requirements or "",
            job_tech_stack=job.tech_stack or "",
        )
        if cached is not None:
            return JobMatchResponse(**cached)

        input_summary = (
            f"job_id={job_id}, resume_id={resume_id}, "
            f"jd_chars={len(job.jd_text or '')}, "
            f"resume_chars={len(resume.content or '')}"
        )

        start_ms = self.ai_call_log_service.current_time_ms()
        try:
            raw = chat_completion(
                system_prompt="你是一个求职顾问。只返回 JSON，不要 markdown 代码块。",
                user_prompt=user_prompt,
            )
            latency_ms = self.ai_call_log_service.current_time_ms() - start_ms
            result = JobMatchResult.model_validate(json.loads(raw))
            set_cached_match(
                model=LLM_MODEL,
                prompt=user_prompt,
                resume_text=resume.content or "",
                job_jd=job.jd_text or "",
                job_requirements=job.requirements or "",
                job_tech_stack=job.tech_stack or "",
                result=result.model_dump(),
            )
            self.ai_call_log_service.record_call(
                provider="deepseek",
                model=LLM_MODEL,
                request_type="job_match",
                prompt=user_prompt,
                input_summary=input_summary,
                output_text=raw,
                latency_ms=latency_ms,
                success=True,
            )
            return JobMatchResponse(
                score=result.score,
                matched_skills=result.matched_skills,
                missing_skills=result.missing_skills,
                summary=result.summary,
                study_suggestions=result.study_suggestions,
            )
        except Exception as exc:
            latency_ms = self.ai_call_log_service.current_time_ms() - start_ms
            self.ai_call_log_service.record_call(
                provider="deepseek",
                model=LLM_MODEL,
                request_type="job_match",
                prompt=user_prompt,
                input_summary=input_summary,
                output_text="",
                latency_ms=latency_ms,
                success=False,
                error_message=str(exc)[:500],
            )
            raise
