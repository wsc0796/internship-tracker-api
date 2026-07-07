# 最终简历证据

## 这批真实 JD 对应的高频要求

- AI Agent / 智能体：13 条样本中 7 条直接相关。
- Python：AI Agent 和测试开发岗位都高频出现。
- 全栈入口：JD 中出现 TypeScript、React、Vue、API 集成，适合和 Agent 提效结合。
- AI 工具和工作流：Dify、扣子、n8n、AI coding、自动化工作流。
- LLM / Agent 框架：LangChain、AutoGPT、Function Calling、Multi-Agent、Memory。
- API 集成与交付：API 调用、测试、文档整理、跨团队协作。
- 测试自动化 / 质量工程：4 条测开 JD 明确要求 pytest/API 自动化/测试用例/稳定性保障。
- Java 后端：1 条纯 Java 后端样本；另外测开 JD 多次出现 Java/Python/C++ 作为脚本和自动化语言。

## 我现在可以写进简历的内容

- FastAPI 后端项目，包含实习岗位、公司、投递记录、简历、学习任务等模块。
- 使用分层架构组织路由、业务逻辑、数据访问和 ORM 模型。
- 接入 LLM 岗位匹配、关键词 RAG 和受控 ReAct Agent。
- 实现规则版 JD 分析接口，可输出岗位方向、技能标签、匹配技能、缺口和行动建议。
- 使用 pytest + TestClient 编写自动化测试，覆盖核心接口和异常场景。
- 可以说明项目通过 mock LLM / Redis 等外部依赖，保证测试不依赖真实外部服务。

## 还不能写进简历的内容

- 不能写已经完成 Spring Boot / Spring Cloud 项目闭环。
- 不能写已经熟练使用 Dify、扣子、n8n 搭建并部署 AI Agent。
- 不能写已经完成 TypeScript/React/Vue 全栈项目。
- 不能写掌握 LangChain、AutoGPT、Memory、Multi-Agent 的完整工程实践。
- 不能写大模型量化、加速、Transformer 工程化经验。
- 不能写 UI 自动化、性能测试、JMeter、testNG 已经有实践经验；当前主要证据是 API/接口测试和 pytest。

## 接下来 7 天最该补的 5 个点

1. 做一个最小全栈入口：TypeScript/React/Vue 调用 `/api/v1/jd-analysis/analyze`。
2. 用 Dify 或扣子做一个“JD 分析 → 技能缺口 → 行动建议”的可截图工作流。
3. 补 `testing_evidence.md`，把 pytest、mock、覆盖率和测开 JD 对应起来。
4. 补 Agent 机制说明：当前项目如何对应 Function Calling 思想，哪些还没有实现。
5. 单独规划 Spring Boot mini CRUD，补 Java 岗最核心证据。
