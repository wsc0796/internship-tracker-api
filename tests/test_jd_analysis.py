from fastapi.testclient import TestClient

from src.schemas.jd_analysis import JDAnalysisRequest
from src.services.jd_analysis import JDAnalysisService

BASE = "/api/v1"


def test_extracts_required_and_bonus_skills() -> None:
    service = JDAnalysisService()

    result = service.analyze(
        JDAnalysisRequest(
            jd_text=(
                "岗位要求：熟悉 Java、Spring Boot、MyBatis、MySQL。\n"
                "加分项：了解 Redis、Docker、Linux。"
            ),
            my_skills=["Java", "MySQL"],
        )
    )

    assert result.required_skills == ["Java", "Spring Boot", "MyBatis", "MySQL"]
    assert result.bonus_skills == ["Redis", "Linux", "Docker"]
    assert result.matched_skills == ["Java", "MySQL"]
    assert result.missing_skills == ["Spring Boot", "MyBatis"]


def test_classifies_skill_before_priority_marker_as_bonus() -> None:
    service = JDAnalysisService()

    result = service.analyze(
        JDAnalysisRequest(
            jd_text=(
                "Java 后端实习，要求 Spring Boot、MyBatis、MySQL，"
                "熟悉 Redis 优先。"
            ),
            my_skills=["Java", "MySQL"],
        )
    )

    assert result.required_skills == ["Java", "Spring Boot", "MyBatis", "MySQL"]
    assert result.bonus_skills == ["Redis"]
    assert result.missing_skills == ["Spring Boot", "MyBatis"]


def test_bonus_section_keeps_previous_skills_required() -> None:
    service = JDAnalysisService()

    result = service.analyze(
        JDAnalysisRequest(
            jd_text="岗位要求：Java、Spring Boot、MySQL 加分项：Redis、Docker。",
            my_skills=["Java"],
        )
    )

    assert result.required_skills == ["Java", "Spring Boot", "MySQL"]
    assert result.bonus_skills == ["Redis", "Docker"]


def test_classifies_ai_application_job_type() -> None:
    service = JDAnalysisService()

    result = service.analyze(
        JDAnalysisRequest(
            jd_text="参与 LLM 应用开发，负责 RAG、Agent、Prompt 优化。",
            my_skills=["Python"],
        )
    )

    assert result.job_type == "ai_application"


def test_calculates_match_score_from_required_skills() -> None:
    service = JDAnalysisService()

    result = service.analyze(
        JDAnalysisRequest(
            jd_text="要求掌握 Python、FastAPI、pytest、接口测试。",
            my_skills=["Python", "FastAPI"],
        )
    )

    assert result.match_score == 50


def test_analyze_jd_endpoint(client: TestClient) -> None:
    resp = client.post(
        f"{BASE}/jd-analysis/analyze",
        json={
            "jd_text": "测试开发实习，需要 Python、pytest、自动化测试、接口测试。",
            "my_skills": ["Python"],
        },
    )

    assert resp.status_code == 200
    body = resp.json()
    assert body["job_type"] == "test_development"
    assert "Python" in body["matched_skills"]
    assert "pytest" in body["missing_skills"]


def test_extracts_real_ai_agent_keywords() -> None:
    service = JDAnalysisService()

    result = service.analyze(
        JDAnalysisRequest(
            jd_text=(
                "AI Agent 实习生，使用 TypeScript 和 Python 进行项目开发，"
                "熟悉 LLM 应用开发，如 OpenAI API、LangChain、Dify，"
                "具备 React、Vue 前端开发能力者优先。"
            ),
            my_skills=["Python", "LLM", "Agent"],
        )
    )

    assert result.job_type == "ai_application"
    assert "TypeScript" in result.required_skills
    assert "LangChain" in result.required_skills
    assert "Dify" in result.required_skills
    assert "React" in result.bonus_skills
    assert "Vue" in result.bonus_skills


def test_extracts_real_java_backend_keywords() -> None:
    service = JDAnalysisService()

    result = service.analyze(
        JDAnalysisRequest(
            jd_text=(
                "技术岗位职责：应用软件、数据资产开发。岗位要求：精通 Java，"
                "熟悉 SpringMVC、SpringBoot、SpringCloud 框架，"
                "熟悉 Oracle、MySQL 等数据库。"
            ),
            my_skills=["Java", "MySQL"],
        )
    )

    assert result.job_type == "java_backend"
    assert "Spring MVC" in result.required_skills
    assert "Spring Boot" in result.required_skills
    assert "Spring Cloud" in result.required_skills
    assert "Oracle" in result.required_skills
