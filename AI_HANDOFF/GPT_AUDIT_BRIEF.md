# GPT 项目审计任务：internship-tracker-api

> **给 GPT 的指令：** 你是技术面试官 + 代码审查员。请审查以下 FastAPI 项目的完整技术细节，
> 找出面向求职展示的所有缺口和漏洞，按优先级排序，并给出一个 Claude Code 可直接执行的修复工作流。

---

## 1. 项目全景

| 项 | 值 |
|----|-----|
| **项目名** | Agentic Internship Coach (internship-tracker-api) |
| **GitHub** | `https://github.com/wsc0796/internship-tracker-api` |
| **技术栈** | FastAPI + SQLAlchemy + SQLite + Redis + DeepSeek LLM |
| **测试** | 81 条 pytest，90% 覆盖率 |
| **规模** | 10 个路由模块，10 个 ORM 模型，7 个 Alembic 迁移 |
| **部署** | Docker + docker-compose + GitHub Actions CI |
| **目标岗位** | Python 后端 / AI 应用开发 / 测试开发 实习生 |
| **作者背景** | 江西农大软工大二下，双非，Java 主技能（另有 Spring Boot 旗舰项目），此项目为 Python+AI 差异化项目 |

### 架构

```text
routes → services → repositories → models (ORM)
  ↓         ↓           ↓            ↓
HTTP层    业务规则    数据访问     SQLAlchemy + SQLite

独立模块：
  src/ai/     → LLM Client + Prompt 模板（OpenAI 兼容，默认 DeepSeek）
  src/cache/  → Redis 缓存（降级可用）
  src/rag/    → jieba 分词 + TF 关键词检索 + LLM 回答
  src/agent/  → ReAct Loop + 工具白名单 + Pydantic 参数校验
```

---

## 2. 逐模块详细审计

### 2.1 基础 CRUD 层（Company / Job / Application / Resume）

| 文件 | 状态 | 测试 | 备注 |
|------|------|------|------|
| `src/api/routes/companies.py` | ✅ | ✅ test_companies.py | 5 个端点 + 4 种错误翻译 |
| `src/api/routes/jobs.py` | ✅ | ✅ test_jobs.py | 5 个端点 + 分页 + 筛选 |
| `src/api/routes/applications.py` | ✅ | ✅ test_applications.py | 7 状态流转 + 幂等 |
| `src/api/routes/resume_router.py` | ✅ | ✅ test_resumes.py | CRUD + 分页 |
| `src/services/company.py` | ✅ | ✅ | 名称去重 + 删除级联检查 |
| `src/services/job.py` | ✅ | ✅ | 公司存在校验 + 标题去重 |
| `src/services/application.py` | ✅ | ✅ | 状态机校验 |
| `src/services/resume_service.py` | ✅ | ✅ | 标准 CRUD Service |
| `src/repositories/company.py` | ✅ | ✅ | SQLAlchemy 查询 |
| `src/repositories/job.py` | ✅ | ✅ | 按公司/技术栈筛选 |
| `src/repositories/application.py` | ✅ | ✅ | 按岗位/状态筛选 |
| `src/repositories/resume_repo.py` | ✅ | ✅ | 分页查询 |
| `src/models/enums.py` | ✅ | ✅ | ApplicationStatus 7 状态枚举 |
| `src/models/company.py` | ✅ | ✅ | Company ORM |
| `src/models/job.py` | ✅ | ✅ | Job ORM（含 jd_text/requirements/tech_stack） |
| `src/models/application.py` | ✅ | ✅ | Application ORM（唯一约束 uq_application_job） |
| `src/models/resume.py` | ✅ | ✅ | Resume ORM（content + skills 字段） |
| `src/schemas/company.py` | ✅ | ✅ | Create/Update/Response 三种 Schema |
| `src/schemas/job.py` | ✅ | ✅ | 同上 + Field 校验 |
| `src/schemas/application.py` | ✅ | ✅ | 同上 |
| `src/schemas/resume.py` | ✅ | ✅ | 同上 |

**本层评分: 🟢 优秀** — 三层架构完整、测试覆盖充分、异常翻译清晰。

### 2.2 AI 层（LLM Client + Job Matching）

| 文件 | 状态 | 测试 | 备注 |
|------|------|------|------|
| `src/ai/llm_client.py` | ✅ | ✅ | OpenAI 兼容客户端，懒初始化，2 次重试，30s 超时 |
| `src/ai/prompts/job_match.txt` | ✅ | ✅ | Prompt 模板文件 |
| `src/services/job_matching_service.py` | ✅ | ✅ test_ai_job_match.py | JD + 简历 → LLM → 匹配分/技能/建议 |
| `src/services/ai_call_log_service.py` | ✅ | ✅ | 每次 LLM 调用全量记录 |
| `src/cache/redis_client.py` | ⚠️ | ❌ 无独立测试 | Redis 连接管理，无连接池配置 |
| `src/cache/ai_result_cache.py` | ✅ | ✅ test_ai_job_match_cache.py | SHA256 hash key + 24h TTL + 降级 |

**本层评分: 🟡 良好** — 核心功能完整，但 redis_client.py 无独立测试，无连接池配置。

### 2.3 JD 分析（规则引擎）

| 文件 | 状态 | 测试 | 备注 |
|------|------|------|------|
| `src/services/jd_analysis.py` | ✅ | ✅ test_jd_analysis.py | 37 条技能规则 + 3 种岗位分类 + 中英文别名 |
| `src/schemas/jd_analysis.py` | ✅ | ✅ | JDAnalysisRequest/Response |
| `src/api/routes/jd_analysis_router.py` | ✅ | ✅ | POST /jd-analysis/analyze |

**本层评分: 🟢 优秀** — 纯规则引擎，零 LLM 成本，毫秒级响应。

### 2.4 RAG 知识库

| 文件 | 状态 | 测试 | 备注 |
|------|------|------|------|
| `src/rag/keyword_retriever.py` | ✅ | ✅ test_rag.py | jieba 分词 + TF 权重 + TopK |
| `src/rag/rag_service.py` | ✅ | ✅ | 检索 → 拼 context → LLM 回答 |
| `src/services/knowledge_service.py` | ✅ | ✅ test_knowledge_documents.py | 知识文档 CRUD |
| `src/repositories/knowledge_repo.py` | ✅ | ✅ | 按 source_type 筛选 |

**本层评分: 🟢 优秀** — 检索+LLM+来源追踪完整。

### 2.5 Agent

| 文件 | 状态 | 测试 | 备注 |
|------|------|------|------|
| `src/agent/react_loop.py` | ✅ | ✅ test_agent.py | ReAct 循环，max_iterations=5 |
| `src/agent/tool_registry.py` | ✅ | ✅ | 4 个工具：查岗位/查简历/搜笔记/建任务 |
| `src/agent/prompts/react_system.txt` | ✅ | ✅ | System prompt 模板 |
| `src/api/routes/agent_router.py` | ✅ | ✅ | POST /agent/chat |
| `src/services/agent_call_log_service.py` | ✅ | ✅ | Agent 调用审计 |

**本层评分: 🟢 优秀** — ReAct 模式完整，安全校验到位（工具白名单/重复检测/迭代上限）。

### 2.6 学习任务管理

| 文件 | 状态 | 测试 | 备注 |
|------|------|------|------|
| `src/services/study_task_service.py` | ✅ | ✅ test_study_tasks.py | CRUD + 状态流转 + 自动 completed_at |
| `src/repositories/study_task_repo.py` | ✅ | ✅ | 按状态/优先级双维度筛选 |

**本层评分: 🟢 优秀**

### 2.7 基础设施

| 项 | 状态 | 备注 |
|----|------|------|
| **README.md** | ✅ | 架构图 + API 列表 + 快速启动 + JD 匹配证据表 |
| **AGENTS.md** | ✅ | AI 助手的项目上下文 |
| **Dockerfile** | ✅ | Python 3.12-slim |
| **docker-compose.yml** | ✅ | app + redis 双服务 |
| **entrypoint.sh** | ✅ | 自动 alembic upgrade head + uvicorn |
| **.env.example** | ✅ | 4 个环境变量 |
| **.gitignore** | ⚠️ | 基本可用，缺 IDE 文件（.idea/.vscode）和 OS 文件（.DS_Store/Thumbs.db） |
| **pyproject.toml** | ⚠️ | 仅有 pytest 配置，缺项目元数据（name/version/description/authors） |
| **requirements.txt** | ⚠️ | `httpx` 重复列出（第 6 行和第 11 行） |
| **GitHub Actions CI** | ✅ | `.github/workflows/test.yml`：ruff + pytest + coverage 80% |
| **Alembic 迁移** | ✅ | 7 个迁移文件，覆盖全部表 |

### 2.8 求职文档 (docs/career/)

| 文件 | 状态 | 备注 |
|------|------|------|
| `jd_samples.md` | ✅ | 10 条真实 JD |
| `jd_analysis_table.md` | ✅ | 逐岗位技能/匹配度分析 |
| `jd_gap_report.md` | ✅ | 能力差距报告 |
| `skill_gap_matrix.md` | ✅ | 技能频率/当前分/目标分矩阵 |
| `weekly_action_plan.md` | ✅ | 周计划 |
| `resume_bullets_draft.md` | ✅ | 多版本简历条目 |
| `fullstack_agent_positioning.md` | ✅ | 求职定位文档 |
| `testing_evidence.md` | ✅ | 测开方向证据 |
| `final_resume_evidence.md` | ✅ | 简历证据清单 |
| `my_profile.md` | ✅ | 用户画像 |

---

## 3. 发现的缺口和漏洞

### 🔴 P0 — 必须立即修复（影响项目可信度）

1. **CI 徽章链接错误**
   - README.md 第 19 行：`![CI](https://github.com/wsc0796/internship-tracker-api/actions/workflows/ci.yml/badge.svg)`
   - 实际 CI 文件是 `test.yml`，徽章会显示 "failing" 或 404
   - **影响：面试官点开 GitHub 看到红色徽章，第一印象崩塌**

2. **GitHub 上有 1 个 commit 未推送**
   - 本地 HEAD 领先 origin/main 1 个 commit：`feat: JD Analysis API`
   - **影响：GitHub 上缺少最新功能（JD 分析模块）**

### 🟡 P1 — 应该修复（影响专业性）

3. **requirements.txt 重复依赖**
   - `httpx` 在第 6 行和第 11 行各出现一次
   - **影响：显得不够细心**

4. **pyproject.toml 缺少项目元数据**
   - 当前只有 `[tool.pytest.ini_options]`
   - 缺少 `[project]` 段（name, version, description, authors, requires-python）
   - **影响：pip install -e . 不可用，项目不够标准化**

5. **.gitignore 不够完整**
   - 缺少：`.idea/`, `.vscode/`, `*.swp`, `.DS_Store`, `Thumbs.db`
   - **影响：IDE 和 OS 文件可能被误提交**

### 🟢 P2 — 可以改进（锦上添花）

6. **redis_client.py 无独立单元测试**
   - 仅通过集成测试间接覆盖
   - **影响：不大，但面试可能被问到"你测了 Redis 连接失败的情况吗"**

7. **CI 缺少类型检查**
   - 没有 mypy 或 pyright 步骤
   - **影响：中等，FastAPI 项目通常不强求类型检查**

8. **没有 pre-commit hooks**
   - 无 `.pre-commit-config.yaml`
   - **影响：代码质量依赖开发者自觉，而非自动化**

9. **缺少 API 版本策略文档**
   - 当前所有接口都在 `/api/v1`，但没有 v2 规划说明
   - **影响：面试可能被问到"你打算怎么管理 API 版本"**

10. **求职文档（docs/career/）不在 GitHub 项目根目录可见**
    - 虽然 README 提到了，但没有链接到具体文件
    - **影响：面试官可能不会点进去看**

---

## 4. 给 GPT 的任务要求

请 GPT 做以下四件事：

### 要求 1：确认缺口判断
上述缺口清单是否准确？有没有遗漏的重要问题？

### 要求 2：补充安全/架构层面的缺口
从以下角度审查：
- SQL 注入风险（SQLAlchemy ORM 使用是否安全）
- 错误信息是否泄露内部细节
- 并发问题（SQLite 多线程）
- LLM API Key 管理是否安全
- CORS 配置是否有
- 速率限制是否存在

### 要求 3：产出优先级修复工作流
按 P0 → P1 → P2 排序，每个任务包含：
```markdown
## 任务 N：[任务名]
- **目标**：[一句话]
- **影响文件**：[具体文件路径]
- **禁止修改**：[哪些不要改]
- **验收标准**：[怎么判断完成了]
```

### 要求 4：产出简历优化建议
基于项目实际内容，给出 3 条 STAR 简历条目的优化版本（比现有 README 中的更好）。

---

## 5. 工作流约定（供 GPT 参考）

GPT 产出的任务单将被 Claude Code 执行。请遵循以下格式：

```markdown
# CODEX_TASK — internship-tracker-api 修复任务单

## 任务 1：修复 CI 徽章
- **目标**：README 中的 CI 徽章指向正确的 workflow 文件
- **影响文件**：README.md
- **禁止修改**：不动 CI 文件本身、不动其他 badge
- **验收**：浏览器打开 GitHub README，徽章显示绿色 passing

## 任务 2：...
```

---

**请 GPT 开始审计，并产出完整任务单。**
