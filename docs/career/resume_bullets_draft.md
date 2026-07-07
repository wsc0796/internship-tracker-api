# 简历项目描述草稿

> 原则：基于真实 JD 和当前偏好，主线调整为全栈 + Agent 提效；Java/Spring 能力仍需保守表达。

## 全栈 + Agent 提效方向

- 设计并实现实习投递管理与 JD 分析后端，提供岗位管理、投递记录、简历管理、JD 技能抽取和能力缺口分析等 RESTful API。
- 围绕“JD 分析 → 技能缺口 → 项目补强建议”设计全栈化工具路线，后端提供结构化分析 API，前端/工作流侧负责交互与提效入口。
- 接入 OpenAI-compatible LLM API，完成岗位与简历匹配分析，并记录调用耗时、成功失败状态和错误信息。
- 实现关键词 RAG 问答服务，返回答案同时附带来源文档和匹配分，支持学习资料检索和求职知识沉淀。
- 实现受控 ReAct Agent，使用工具白名单、Pydantic 参数校验、迭代上限和副作用开关降低自动化风险。
- 新增规则版 JD 分析接口，支持从 JD 文本中抽取 AI Agent、Python、Dify、LangChain、TypeScript、Spring 等技能词，输出岗位方向、匹配技能、缺口和行动建议。

## Java 后端方向

- 设计并实现实习投递管理后端，采用 Routes、Services、Repositories、Models 分层架构，覆盖公司、岗位、投递记录等核心业务。
- 实现岗位和投递记录 CRUD、状态流转、重复数据校验和级联删除保护，提升数据一致性和接口可维护性。
- 使用 SQLAlchemy + Alembic 管理数据模型和迁移，具备后端数据库建模、迁移和接口测试经验。
- 为核心接口编写 pytest 接口测试，覆盖正常流程、重复创建、资源不存在和删除冲突等场景。
- 注意：当前不能写“已完成 Spring Boot / Spring Cloud 项目”，只能写后端工程能力与后续 Java 补强计划。

## 测试开发方向

- 使用 pytest + FastAPI TestClient 为后端接口编写自动化测试，覆盖 CRUD、状态流转、AI mock、RAG、Agent 和 JD Analysis 核心路径。
- 对外部 LLM 和 Redis 依赖进行 mock 或降级验证，保证测试不依赖真实外部服务。
- 为 JD 分析核心逻辑补充技能抽取、岗位方向判断、匹配分计算和中英文技能关键词识别测试。
- 在 README 和求职文档中记录运行、测试、接口示例和项目边界，提升项目可验证性。

## 针对 JD-008：AI 研究实习生（Python/Agent/LLM）

> 岗位要求：Python、Agent、LLM、提示词优化、知识库问答、大模型调优

- 开发基于 FastAPI 的分层后端系统，提供 RESTful CRUD 接口和数据库迁移支持。
- 接入 OpenAI-compatible LLM API，实现岗位匹配分析引擎，包含调用审计（记录每次调用的模型、耗时、成功/失败）、错误处理和日志记录。
- 构建关键词 RAG 问答服务，使用 jieba 分词 + TF 关键词检索，返回答案时附带来源文档和匹配分，支持知识库检索场景。
- 实现受控 ReAct Agent，含工具白名单、Pydantic 参数校验、副作用开关和迭代上限，确保 Agent 行为可预测、可审计。
- 编写 81 个 pytest 自动化测试，覆盖 CRUD、AI mock、RAG 和 Agent 核心路径，外部服务全部 mock，覆盖率达 90%。

## 针对 JD-012：PingCAP 测试开发实习生（TiDB 云平台）

> 岗位要求：API/UI 自动化测试、pytest、LLM 经验、测试框架、英文文档

- 使用 pytest + FastAPI TestClient 为后端 API 编写 81 个自动化测试，覆盖正常流程、边界条件和异常场景，代码覆盖率达 90%。
- 对外部依赖（LLM API、Redis）进行完整 mock，通过 monkeypatch 和 httpx MockTransport 实现不依赖真实外部服务的隔离测试。
- 为 JD 分析核心逻辑补充结构化测试：技能抽取、岗位方向判断、多语言技能词识别和中英文混合文本处理。
- 对基于 LLM 的应用工具开发经验——实现 LLM 调用审计、缓存降级、Prompt 模板化和错误回退机制。
- 使用 GitHub Actions 配置 CI 流水线，自动运行 ruff 代码检查和 pytest 覆盖率测试。
- （加分）具备英文技术文档编写能力：README、Swagger 接口文档、求职文档均为英文兼容格式。

## 暂时不要写进简历

- 不写”熟练 Spring Cloud”，真实 Java JD 要求到了，但当前项目没有对应证据。
- 不写”熟练 Dify/扣子/n8n 部署 Agent”，目前只是截图 JD 要求，还没有实操证据。
- 不写”已完成 React/Vue 全栈项目”，目前只是确定路线，还没有前端证据。
- 不写”掌握 Multi-Agent / Memory / 大模型量化加速”，当前项目只覆盖应用层 Agent。
