# Agentic Internship Coach

**该项目证明了以下能力：**

- **后端 API 开发**：FastAPI 分层架构，覆盖 CRUD、状态机、级联保护、分页筛选
- **AI 工程化**：LLM API 调用 + 调用审计 + Redis 缓存降级 + Prompt 设计
- **RAG 检索系统**：关键词分词 + 来源追踪 + 匹配分排序
- **ReAct Agent**：工具白名单 + Pydantic 校验 + 副作用开关 + 迭代上限
- **测试驱动开发**：84 个测试，90% 覆盖率，外部服务全部 mock
- **数据库设计**：SQLAlchemy + Alembic 迁移，7 张表，外键约束，状态流转
- **规则引擎**：JD 技能抽取、岗位判断、能力差距分析的规则版实现
- **求职闭环**：JD 收集 → 能力差距分析 → 简历证据沉淀 → 投递追踪

---

> **求职定位**：Python 后端 / AI 应用开发 / 测试开发实习生
**当前技术栈**：FastAPI · SQLAlchemy · Redis · pytest · LLM API · RAG · ReAct Agent

[![CI](https://github.com/wsc0796/internship-tracker-api/actions/workflows/test.yml/badge.svg)](https://github.com/wsc0796/internship-tracker-api/actions/workflows/test.yml)

## 架构

```
routes → services → repositories → models
  ↓         ↓           ↓            ↓
HTTP层    业务规则    数据访问     ORM模型
```

| 层 | 目录 | 职责 |
|---|------|------|
| Routes | `src/api/routes/` | HTTP 端点，请求/响应处理 |
| Services | `src/services/` | 业务规则，校验，异常定义 |
| Repositories | `src/repositories/` | 数据库操作，查询封装 |
| Models | `src/models/` | SQLAlchemy ORM 模型 |
| Schemas | `src/schemas/` | Pydantic 请求/响应模型 |
| AI | `src/ai/` | LLM Client + Prompt |
| Cache | `src/cache/` | Redis 缓存 |
| RAG | `src/rag/` | 关键词检索 + RAG 服务 |
| Agent | `src/agent/` | 工具注册 + ReAct 循环 |
| Career Docs | `docs/career/` | JD 样本、技能差距、周计划、简历证据 |

## 快速开始

### 本地启动

```bash
pip install -r requirements.txt
alembic upgrade head
uvicorn src.main:app --reload --port 8000
```

访问 http://127.0.0.1:8000/docs 查看 Swagger 文档。

### Docker 启动

```bash
docker compose up -d
curl http://localhost:8000/health
```

## API 列表

所有接口前缀：`/api/v1`

### Companies / Jobs / Applications / Resumes

| 模块 | 端点 | 特性 |
|------|------|------|
| Companies | CRUD + 分页 | 名称唯一约束，有岗位时禁止删除 |
| Jobs | CRUD + 按公司/技术栈筛选 | 同公司标题唯一，有投递时禁止删除 |
| Applications | CRUD + 按岗位/状态筛选 | 7 状态流转，幂等，自动 applied_at |
| Resumes | CRUD + 分页 | 简历内容存储 |

### AI 岗位匹配

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/ai/jobs/{id}/match` | AI 分析岗位-简历匹配度 |

每次调用记录 AiCallLog（模型、耗时、成功/失败）。结果缓存到 Redis（24h TTL），Redis 不可用时降级直接调 LLM。

### Knowledge & RAG

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/knowledge/documents` | 上传学习笔记 |
| GET | `/knowledge/documents` | 笔记列表（按 source_type 筛选） |
| GET | `/knowledge/documents/{id}` | 笔记详情 |
| DELETE | `/knowledge/documents/{id}` | 删除笔记 |
| POST | `/rag/answer` | 关键词 RAG 问答（返回带来源的答案） |

### Study Tasks

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/study-tasks` | 创建学习任务 |
| GET | `/study-tasks?status=&priority=` | 任务列表（双维度筛选） |
| GET | `/study-tasks/{id}` | 任务详情 |
| PATCH | `/study-tasks/{id}/status` | 更新状态（done 自动设 completed_at） |
| DELETE | `/study-tasks/{id}` | 删除任务 |

### Agent

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/agent/chat` | ReAct Agent（自动调工具生成学习计划） |

Agent 工具：`get_job_requirements` / `get_resume_skills` / `search_learning_notes` / `create_study_task`（受 `create_tasks` 开关控制）。

### JD Analysis

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/jd-analysis/analyze` | 规则版 JD 技能抽取、岗位方向判断和能力缺口建议 |

请求示例：

```json
{
  "jd_text": "Java 后端实习，要求 Spring Boot、MyBatis、MySQL，熟悉 Redis 优先。",
  "my_skills": ["Java", "MySQL", "Git"]
}
```

响应示例：

```json
{
  "job_type": "java_backend",
  "required_skills": ["Java", "Spring Boot", "MyBatis", "MySQL"],
  "bonus_skills": ["Redis"],
  "matched_skills": ["Java", "MySQL"],
  "missing_skills": ["Spring Boot", "MyBatis"],
  "match_score": 50,
  "next_actions": [
    "围绕 Spring Boot 做一个最小项目证据：接口、测试、README 示例三件套。",
    "围绕 MyBatis 做一个最小项目证据：接口、测试、README 示例三件套。"
  ]
}
```

## 求职闭环文档

`docs/career/` 是本项目的实习求职操作台：

- `jd_samples.md`：粘贴 10 条真实 JD。
- `jd_analysis_table.md`：记录每个岗位的技能、匹配度、缺口和投递反馈。
- `skill_gap_matrix.md`：汇总技能频率、当前分数、目标分数和补强方式。
- `weekly_action_plan.md`：第 1 周 JD 分析、项目补强、简历证据计划。
- `resume_bullets_draft.md`：按全栈 + Agent、Java 后端保守版、测试开发版拆分简历描述。
- `fullstack_agent_positioning.md`：全栈 + Agent 求职定位、能力树和作品路线。
- `testing_evidence.md`：测试自动化 / 质量工程证据，与测开 JD 对齐。
- `final_resume_evidence.md`：区分现在能写进简历和暂时不能写的内容。

## 面试展示入口

> 面试官 30 秒快速定位：按以下顺序查看即可理解项目价值。

| 你想了解 | 看这里 | 为什么 |
|---------|--------|--------|
| 项目能做什么 | [API 列表](#api-列表) + Swagger `/docs` | 10 个模块、25+ 端点一览 |
| 代码质量 | `pytest -v --cov=src` → 84 tests / 90% | CI 自动验证 |
| 架构设计 | [架构](#架构) + `src/api/dependencies.py` | 三层分层 + 依赖注入 |
| AI 集成 | `src/ai/llm_client.py` + `src/services/job_matching_service.py` | LLM 调用 + 缓存降级 + 审计 |
| Agent 实现 | `src/agent/react_loop.py` + `src/agent/tool_registry.py` | ReAct Loop + 工具白名单 |
| 求职业务理解 | `docs/career/` → [求职闭环文档](#求职闭环文档) | JD → 技能差距 → 学习计划闭环 |
| 安全与边界 | [安全边界](#安全边界) + [当前范围](#当前范围) | SQL注入防护、日志脱敏、MVP边界 |

### 面试可深讲的 3 个模块

1. **JD 分析规则引擎**（`src/services/jd_analysis.py`：37 条技能规则 → 必备/加分分离 → 岗位分类 → 匹配分 → 学习建议，纯 Python 零 LLM 成本，毫秒级响应）
2. **AI 匹配 + Redis 缓存降级**（`src/services/job_matching_service.py`：JD+简历 → DeepSeek LLM → SHA256 缓存 key → Redis 24h TTL → 不可用时降级直调。面试能讲：为什么不用精确匹配？缓存 key 为什么选 SHA256？降级策略怎么设计的？）
3. **ReAct Agent 安全设计**（`src/agent/react_loop.py`：工具白名单 + Pydantic 参数校验 + `create_tasks` 副作用开关 + 重复调用检测 + 最大迭代上限。面试能讲：Agent 安全风险有哪些？你的设计怎么防的？）

## 数据库迁移

```bash
alembic upgrade head       # 应用所有迁移
alembic downgrade -1       # 回退一个版本
alembic revision --autogenerate -m "描述"   # 生成新迁移
```

## 测试

```bash
pytest -v                                               # 运行测试
pytest -v --cov=src --cov-fail-under=80                 # 覆盖率
ruff check .                                            # 代码检查
```

## 技术栈

- **框架**: FastAPI + Pydantic
- **数据库**: SQLite + SQLAlchemy + Alembic
- **缓存**: Redis（降级可用）
- **LLM**: OpenAI-compatible API（默认 DeepSeek）
- **RAG**: jieba 分词 + TF 关键词检索
- **Agent**: 手写 ReAct Loop + 工具白名单 + Pydantic 参数校验
- **测试**: pytest + pytest-cov + monkeypatch (全部外部服务 mock)
- **代码质量**: ruff
- **部署**: Docker + docker-compose + GitHub Actions CI

## 技术亮点

- **分层架构**: routes → services → repositories → models，每层可独立测试
- **数据库迁移**: 7 个 Alembic 迁移，支持 upgrade/downgrade
- **状态机**: Application 7 状态声明式转换表，幂等 200，自动时间戳
- **级联删除保护**: 外键依赖存在时拒绝删除，返回 409
- **AI 调用审计**: 每次 LLM 调用记录 AiCallLog/AgentCallLog
- **Redis 降级**: 缓存不可用时自动回退直接调 LLM
- **RAG 来源追踪**: 每个回答附带检索到的文档来源和匹配分
- **Agent 安全**: 工具白名单 + Pydantic 参数校验 + 副作用开关 + 重复检测 + 迭代上限
- **JD 分析闭环**: 规则版技能抽取 + 岗位方向判断 + 缺口建议 + 求职文档沉淀
- **测试覆盖**: 84 条测试，90% 覆盖率，外部依赖全部 mock

## JD 匹配证据

以下映射基于 13 条真实 JD 样本的分析结果，证明本项目与市场的对齐程度。

| JD 高频要求 | 项目证据 | 匹配岗位示例 |
|-------------|---------|-------------|
| **Python 后端 / FastAPI** | 完整的 routes → services → repositories → models 分层架构 | JD-008 AI 研究实习生 |
| **LLM API 调用** | OpenAI-compatible 客户端 + 调用审计 + 失败记录 | JD-008、JD-007 |
| **Prompt / RAG / Agent** | Keyword RAG（来源追踪 + 匹配分）+ ReAct Agent（工具白名单） | JD-006、JD-009 |
| **pytest 自动化测试** | 84 个测试，90% 覆盖率，外部服务全部 mock | JD-012 PingCAP 测开 |
| **缓存与降级** | Redis 缓存，不可用时自动降级到实时 LLM 调用 | JD-003（Java 后端通用要求）|
| **数据库设计与迁移** | SQLAlchemy + Alembic，7 张表，外键约束，级联保护 | JD-003、JD-011 |
| **API 设计** | RESTful CRUD + 分页 + 筛选 + 状态机 + 幂等 | JD-010 |
| **Git / CI** | GitHub 管理，CI 自动 ruff + pytest + coverage | 通用要求 |
| **求职业务理解** | `docs/career/` 完整求职文档 + `/jd-analysis/analyze` 规则引擎 | 展示工程思维和主动性 |

## 环境变量

| 变量 | 必需 | 默认值 | 说明 |
|------|------|--------|------|
| `DATABASE_URL` | 否 | `sqlite:///./internship_tracker.db` | 数据库连接 |
| `REDIS_URL` | 否 | `redis://localhost:6379/0` | Redis 缓存（不可用时自动降级） |
| `LLM_API_KEY` | 否 | （空） | LLM API Key。**不配置时 CRUD 可用，AI/RAG/Agent 返回 503** |
| `LLM_BASE_URL` | 否 | `https://api.deepseek.com/v1` | OpenAI 兼容 API 地址 |
| `LLM_MODEL` | 否 | `deepseek-chat` | 模型名 |
| `LOG_FULL_AI_PROMPT` | 否 | `false` | 设为 `true` 时 AI 日志记录完整 prompt（默认仅记录 hash/长度） |
| `CORS_ALLOW_ORIGINS` | 否 | `http://localhost:5173,...` | 逗号分隔的允许跨域来源 |

## 安全边界

- **数据访问**：所有查询通过 SQLAlchemy ORM 构造，不拼接用户输入到 raw SQL。
- **AI 日志**：默认仅记录 prompt hash、字符数、延迟和摘要；完整 prompt 需显式开启 `LOG_FULL_AI_PROMPT=true`。
- **LLM Key**：不配置 key 时启动不强制失败，AI 接口返回 503 + 结构化错误码。
- **CORS**：使用 allowlist 配置，不使用 `allow_origins=["*"]`。
- **Agent**：仅允许白名单工具，不访问文件系统/shell/外部 URL；`create_tasks` 受开关控制。

## 当前范围

单用户本地 MVP，SQLite 数据库，不含认证/多租户/权限。

SQLite 设置 `check_same_thread=False` 适配 FastAPI 多线程，但**不适合多用户高并发写入**。若部署为多人服务，应迁移到 PostgreSQL/MySQL。不建议无认证情况下公网裸部署。
