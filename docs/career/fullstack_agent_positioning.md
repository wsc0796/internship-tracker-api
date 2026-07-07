# 全栈 + Agent 求职定位

## 定位一句话

主投“全栈 + Agent 提效”方向：能用后端 API 承接业务数据，用 TypeScript/前端做可交互入口，用 Agent / 工作流工具提升开发、分析和交付效率。

## 为什么这个方向更适合当前 JD

- 真实 JD 中 AI Agent / AI 应用岗位占 7/13，是当前最大机会方向。
- 多个岗位同时出现 Python、TypeScript、API 调用、测试、文档、Dify、扣子、n8n、LangChain、OpenAI API。
- 新增测开 JD 明确出现 pytest、API 自动化、UI 自动化、性能测试，说明测试自动化可以作为全栈 Agent 项目的第二能力标签。
- 纯后端 JD 只有 1 条，且要求 Java/Spring 证据；当前项目的强项是 Python 后端 + AI 工程化。
- 全栈 + Agent 可以把现有 FastAPI 项目继续利用起来，不需要推倒重来。

## 能力树

| 能力层 | 目标能力 | 当前证据 | 下一步最小证据 |
|---|---|---|---|
| 后端底座 | RESTful API、数据模型、测试、部署 | FastAPI、Jobs/Applications、pytest、Docker | 保持测试和 README 示例 |
| 全栈入口 | TypeScript、React/Vue、API 集成 | 当前不足 | 做一个最小页面或 TS 脚本调用 JD Analysis API |
| Agent 提效 | LLM API、工具调用、工作流编排 | ReAct Agent、RAG、AI match | 做 Dify/扣子/n8n 版 JD 分析工作流 |
| 交付能力 | 文档、测试、可演示、可复盘 | README、docs/career、pytest | 补截图、curl 示例、3 分钟讲解稿 |

## 项目路线

### 第 1 步：保持后端项目可信

- 不大改 FastAPI 架构。
- 保持 `/api/v1/jd-analysis/analyze` 可运行、可测试、可解释。
- 继续用 pytest 证明工程质量。

### 第 2 步：补一个最小全栈入口

- 不做复杂前端系统。
- 做一个最小 TypeScript/React/Vue demo：输入 JD 文本和个人技能，调用 JD Analysis API，展示岗位方向、匹配技能、缺口和行动建议。
- 目标是证明“我能把后端能力包装成用户可用的工具”。

### 第 3 步：补一个 Agent 工作流证据

- 用 Dify、扣子或 n8n 做同样的 JD 分析工作流。
- 输入：JD 文本、我的技能。
- 输出：岗位方向、技能标签、缺口、下一步项目补强任务。
- 交付物：流程截图、节点说明、失败边界、README 说明。

## 投递策略

- 主投：全栈开发实习、AI 应用开发实习、AI Agent 实习、低代码/自动化工作流实习。
- 谨慎投：纯 AI Agent 算法/工程师，除非补 Linux、C++、Transformer、Memory、Multi-Agent 深层证据。
- 辅助投：Java 后端实习，前提是另补 Spring Boot mini CRUD。
- 第二选择：测试开发实习，优先投 Python/pytest/API 自动化/LLM 工具相关岗位。

## 简历关键词

- FastAPI
- RESTful API
- TypeScript
- React / Vue
- LLM API
- Agent
- RAG
- Dify / 扣子 / n8n
- API 集成
- pytest
- Docker
- Git
