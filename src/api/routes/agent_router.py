import json
from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from src.agent.react_loop import react_loop
from src.agent.tool_registry import (
    CreateStudyTaskArgs,
    GetJobRequirementsArgs,
    GetResumeSkillsArgs,
    SearchLearningNotesArgs,
    ToolSpec,
)
from src.database import get_db
from src.rag.keyword_retriever import retrieve
from src.repositories.agent_call_log_repo import SqlAlchemyAgentCallLogRepository
from src.repositories.job import SqlAlchemyJobRepository
from src.repositories.knowledge_repo import SqlAlchemyKnowledgeDocumentRepository
from src.repositories.resume_repo import SqlAlchemyResumeRepository
from src.repositories.study_task_repo import SqlAlchemyStudyTaskRepository

router = APIRouter(prefix="/agent", tags=["agent"])


def _build_tools(
    db: Session,
    job_id: int,
    resume_id: int,
    create_tasks: bool,
    created_task_ids: list[int],
) -> dict[str, ToolSpec]:
    job_repo = SqlAlchemyJobRepository(db)
    resume_repo = SqlAlchemyResumeRepository(db)
    knowledge_repo = SqlAlchemyKnowledgeDocumentRepository(db)

    tools: dict[str, ToolSpec] = {
        "get_job_requirements": ToolSpec(
            description="获取当前岗位的技能要求、JD 描述和技术栈",
            args_model=GetJobRequirementsArgs,
            function=lambda job_id_arg=None: _get_job_requirements(
                job_repo, job_id
            ),
        ),
        "get_resume_skills": ToolSpec(
            description="获取当前简历中的技能列表",
            args_model=GetResumeSkillsArgs,
            function=lambda resume_id_arg=None: _get_resume_skills(
                resume_repo, resume_id
            ),
        ),
        "search_learning_notes": ToolSpec(
            description="在学习笔记中搜索相关内容",
            args_model=SearchLearningNotesArgs,
            function=lambda query: _search_notes(knowledge_repo, query),
        ),
    }
    if create_tasks:
        task_repo = SqlAlchemyStudyTaskRepository(db)
        tools["create_study_task"] = ToolSpec(
            description="创建一个学习任务",
            args_model=CreateStudyTaskArgs,
            function=lambda title, priority, description,
            related_job_id=None: _create_task(
                task_repo, title, priority, description, related_job_id, created_task_ids
            ),
        )
    return tools


def _get_job_requirements(job_repo: Any, job_id: int) -> dict:
    job = job_repo.get(job_id)
    if job is None:
        return {"error": f"Job {job_id} not found"}
    return {
        "title": job.title,
        "requirements": job.requirements,
        "tech_stack": job.tech_stack,
        "jd_text": job.jd_text,
    }


def _get_resume_skills(resume_repo: Any, resume_id: int) -> dict:
    resume = resume_repo.get(resume_id)
    if resume is None:
        return {"error": f"Resume {resume_id} not found"}
    return {"name": resume.name, "skills": resume.skills}


def _search_notes(knowledge_repo: Any, query: str) -> list[dict]:
    docs = knowledge_repo.get_all_for_search()
    doc_dicts = [{"id": d.id, "title": d.title, "content": d.content} for d in docs]
    return retrieve(query, doc_dicts, top_k=5)


def _create_task(
    task_repo: Any,
    title: str,
    priority: str,
    description: str,
    related_job_id: int | None,
    created_task_ids: list[int],
) -> dict:
    from src.schemas.study_task import StudyTaskCreate

    task = task_repo.create(
        StudyTaskCreate(
            title=title,
            priority=priority,
            description=description,
            related_job_id=related_job_id,
            created_by="agent",
        )
    )
    created_task_ids.append(task.id)
    return {"id": task.id, "title": task.title, "status": task.status}


@router.post("/chat")
def agent_chat(
    body: dict,
    db: Annotated[Session, Depends(get_db)],
) -> dict:
    job_id = body.get("job_id")
    resume_id = body.get("resume_id")
    message = body.get("message", "")
    create_tasks = body.get("create_tasks", False)

    if not message.strip():
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="message is required",
        )

    if job_id is None or resume_id is None:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="job_id and resume_id are required",
        )

    created_task_ids: list[int] = []
    tools = _build_tools(db, job_id, resume_id, create_tasks, created_task_ids)

    context_message = (
        f"当前上下文：岗位 ID={job_id}，简历 ID={resume_id}。"
        f"岗位和简历数据可通过对应工具获取。用户问题：{message}"
    )

    result = react_loop(
        user_message=context_message,
        tools=tools,
    )

    log_repo = SqlAlchemyAgentCallLogRepository(db)
    log_repo.create(
        {
            "job_id": job_id,
            "resume_id": resume_id,
            "message_summary": message[:200],
            "tools_called": json.dumps(result.tools_called),
            "iterations": result.iterations,
            "success": True,
        }
    )

    return {
        "answer": result.answer,
        "iterations": result.iterations,
        "tools_called": result.tools_called,
        "created_task_ids": created_task_ids,
    }
