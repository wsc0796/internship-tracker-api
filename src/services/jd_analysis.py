from dataclasses import dataclass

from src.schemas.jd_analysis import JDAnalysisRequest, JDAnalysisResponse


@dataclass(frozen=True)
class SkillRule:
    name: str
    aliases: tuple[str, ...]


SKILL_RULES: tuple[SkillRule, ...] = (
    SkillRule("Java", ("java",)),
    SkillRule("JavaScript", ("javascript", "js")),
    SkillRule("TypeScript", ("typescript", "ts")),
    SkillRule("Node.js", ("node.js", "nodejs")),
    SkillRule("Spring Boot", ("spring boot", "springboot")),
    SkillRule("Spring MVC", ("springmvc", "spring mvc")),
    SkillRule("Spring Cloud", ("springcloud", "spring cloud")),
    SkillRule("MyBatis", ("mybatis", "mybatis-plus")),
    SkillRule("MySQL", ("mysql",)),
    SkillRule("Oracle", ("oracle",)),
    SkillRule("Redis", ("redis",)),
    SkillRule("Linux", ("linux",)),
    SkillRule("Docker", ("docker",)),
    SkillRule("Git", ("git", "github")),
    SkillRule("Python", ("python",)),
    SkillRule("FastAPI", ("fastapi",)),
    SkillRule("pytest", ("pytest",)),
    SkillRule("LLM", ("llm", "大模型", "large language model")),
    SkillRule("RAG", ("rag", "检索增强", "retrieval augmented")),
    SkillRule("Agent", ("agent", "智能体")),
    SkillRule("Function Calling", ("function calling", "工具调用")),
    SkillRule("Multi-Agent", ("multi-agent", "多代理", "多智能体")),
    SkillRule("Memory", ("memory", "长期记忆", "短期记忆")),
    SkillRule("Prompt", ("prompt", "提示词")),
    SkillRule("LangChain", ("langchain",)),
    SkillRule("Dify", ("dify",)),
    SkillRule("n8n", ("n8n",)),
    SkillRule("Coze", ("扣子", "coze")),
    SkillRule("React", ("react",)),
    SkillRule("Vue", ("vue",)),
    SkillRule("NLP", ("nlp", "自然语言处理")),
    SkillRule("机器学习", ("机器学习", "machine learning")),
    SkillRule("Transformer", ("transformer",)),
    SkillRule("C/C++", ("c++", "c/c++")),
    SkillRule("自动化测试", ("自动化测试", "test automation")),
    SkillRule("接口测试", ("接口测试", "api test", "api testing")),
)

JOB_TYPE_RULES: dict[str, tuple[str, ...]] = {
    "java_backend": (
        "java",
        "spring boot",
        "springboot",
        "mybatis",
        "mysql",
        "oracle",
        "redis",
        "spring mvc",
        "springmvc",
        "spring cloud",
        "springcloud",
        "后端",
        "服务端",
        "技术岗位",
    ),
    "ai_application": (
        "llm",
        "大模型",
        "rag",
        "agent",
        "智能体",
        "prompt",
        "langchain",
        "dify",
        "n8n",
        "扣子",
        "function calling",
        "multi-agent",
        "memory",
        "openai api",
        "ai 应用",
        "ai应用",
        "ai agent",
        "ai工具",
    ),
    "test_development": (
        "测试开发",
        "自动化测试",
        "接口测试",
        "pytest",
        "测试工具",
        "质量保障",
    ),
}

BONUS_MARKERS = ("加分", "优先", "bonus", "plus", "nice to have")
CLAUSE_DELIMITERS = ("。", "；", ";", "，", ",", "\n")


def _contains_any(text: str, aliases: tuple[str, ...]) -> bool:
    normalized = text.lower()
    return any(alias.lower() in normalized for alias in aliases)


def _extract_skills(text: str) -> list[str]:
    return [rule.name for rule in SKILL_RULES if _contains_any(text, rule.aliases)]


def _unique_in_rule_order(skills: list[str]) -> list[str]:
    seen = set(skills)
    return [rule.name for rule in SKILL_RULES if rule.name in seen]


def _split_required_and_bonus(jd_text: str) -> tuple[list[str], list[str]]:
    required: list[str] = []
    bonus: list[str] = []

    for line in jd_text.splitlines():
        marker_hits = [
            (line.lower().find(marker), marker)
            for marker in BONUS_MARKERS
            if marker in line.lower()
        ]
        if marker_hits:
            split_at, marker = min(
                (hit for hit in marker_hits if hit[0] >= 0), key=lambda hit: hit[0]
            )
            before_marker = line[:split_at]
            if marker == "优先":
                last_delimiter = max(
                    [before_marker.rfind(delimiter) for delimiter in CLAUSE_DELIMITERS]
                )
                required.extend(_extract_skills(before_marker[: last_delimiter + 1]))
                bonus.extend(_extract_skills(before_marker[last_delimiter + 1 :]))
            else:
                required.extend(_extract_skills(before_marker))
            bonus.extend(_extract_skills(line[split_at:]))
        else:
            required.extend(_extract_skills(line))

    required_skills = _unique_in_rule_order(required)
    bonus_skills = _unique_in_rule_order(bonus)
    return (
        [skill for skill in required_skills if skill not in bonus_skills],
        bonus_skills,
    )


def _classify_job_type(jd_text: str) -> str:
    normalized = jd_text.lower()
    scores = {
        job_type: sum(1 for keyword in keywords if keyword in normalized)
        for job_type, keywords in JOB_TYPE_RULES.items()
    }
    best_type, best_score = max(scores.items(), key=lambda item: item[1])
    return best_type if best_score > 0 else "other"


def _normalize_my_skills(my_skills: list[str]) -> list[str]:
    return _extract_skills(" ".join(my_skills))


class JDAnalysisService:
    def analyze(self, data: JDAnalysisRequest) -> JDAnalysisResponse:
        required_skills, bonus_skills = _split_required_and_bonus(data.jd_text)
        all_jd_skills = _unique_in_rule_order(required_skills + bonus_skills)
        my_skills = set(_normalize_my_skills(data.my_skills))

        matched_skills = [skill for skill in all_jd_skills if skill in my_skills]
        target_skills = required_skills or all_jd_skills
        missing_skills = [skill for skill in target_skills if skill not in my_skills]

        match_score = 0
        if target_skills:
            match_score = round(len(matched_skills) / len(target_skills) * 100)

        return JDAnalysisResponse(
            job_type=_classify_job_type(data.jd_text),
            required_skills=required_skills,
            bonus_skills=bonus_skills,
            matched_skills=matched_skills,
            missing_skills=missing_skills,
            match_score=match_score,
            next_actions=self._build_next_actions(missing_skills, bonus_skills),
        )

    def _build_next_actions(
        self, missing_skills: list[str], bonus_skills: list[str]
    ) -> list[str]:
        if not missing_skills and not bonus_skills:
            return ["整理已有项目证据，把匹配技能写进 README 和简历项目描述。"]

        actions = [
            f"围绕 {skill} 做一个最小项目证据：接口、测试、README 示例三件套。"
            for skill in missing_skills[:5]
        ]
        for skill in bonus_skills[:2]:
            if skill not in missing_skills:
                actions.append(f"把 {skill} 作为加分项补到项目亮点或后续任务。")
        return actions
