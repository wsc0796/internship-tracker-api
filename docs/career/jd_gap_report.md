# JD 能力差距分析报告

> 当前状态：已整理 `D:\岗位JD` 中 18 张截图，合并为 13 条真实岗位样本。样本结构是：AI Agent / AI 应用 7 条，测试开发 4 条，Java 开发 1 条，AI 产品 1 条。基于你的偏好，求职主线调整为“全栈 + Agent 提效”，测试自动化 / 质量工程作为第二能力标签。

## 一、JD 高频技能统计

### Java 后端实习

当前真实样本：1 条，来自广电运通相关技术岗位截图；另外华为软件开发/测试岗位与 Java/Python 自动化测试有交叉。

- 高频技能词：Java、Spring MVC、Spring Boot、Spring Cloud、Oracle、MySQL、功能测试、生产维护、技术文档
- 必备技能：Java 编程、Spring 生态、数据库、功能开发、缺陷定位、技术文档
- 加分技能：规范编码、生产问题排查、沟通协调、抗压能力
- 对项目的要求：必须有 Java/Spring 项目证据；仅靠 FastAPI 项目不能完全覆盖该方向
- 对简历的要求：如果投 Java 岗，只能把本项目写成“后端工程能力证据”，不能写成 Java 项目

### AI 应用 / Agent 实习

当前真实样本：7 条，是截图中最集中的机会方向。

- 高频技能词：AI Agent、Python、LLM、API 调用、提示词优化、知识库问答、RAG、TypeScript、AI 工具、Dify、扣子、n8n、LangChain、Function Calling、Multi-Agent、Memory、Linux、Git、React/Vue
- 必备技能：能用后端 API 承接业务，用 TypeScript/前端做入口，用 AI 工具或代码搭建 Agent / 工作流，能测试和整理文档
- 加分技能：OpenAI API、LangChain、Dify、React/Vue、Chatbot、可展示个人作品、0-1 项目经验、自动化工作流
- 对项目的要求：项目要能证明“不是只会聊天式使用 AI”，而是能把 AI 能力工程化成接口、流程、工具调用和文档
- 对简历的要求：突出 FastAPI + LLM + RAG + Agent + 测试，不夸大算法能力

### 测试开发实习

当前真实样本：4 条，来自华为、单元测试方向、PingCAP TiDB 云平台、安全测试方向。

- 高频技能词：Python、Java、C++、Go、JS、pytest、testing、testNG、JMeter、API 自动化、UI 自动化、性能测试、压力测试、功能测试、单元测试、测试用例、测试工具链、稳定性
- 必备技能：至少一门编程语言、测试用例设计、自动化脚本、缺陷定位、文档记录、测试执行
- 加分技能：LLM 应用工具开发、pytest、API 自动化、性能测试、英文技术文档、开源项目经验
- 对项目的要求：必须把当前 pytest、TestClient、mock LLM/Redis、覆盖率结果包装成可验证的质量工程证据
- 对简历的要求：不要只写“写过测试”，要写测试对象、覆盖场景、外部依赖如何 mock、如何保证核心逻辑稳定

## 二、我的能力匹配度

评分标准：0 完全不会；1 听过；2 跟教程做过；3 项目里用过；4 能讲清原理和场景；5 能独立实现、测试、部署、写进简历。

| 技能 | 当前分数 | 依据 |
|---|---:|---|
| Java | 2 | Java 后端和测开 JD 都出现；当前证据不足 |
| Spring Boot | 2 | 学习中；当前主项目不是 Spring Boot |
| MyBatis | 1 | 当前真实样本未出现，但 Java 岗常见，仍需补 |
| MySQL | 2 | 有数据库基础；当前项目使用 SQLite + SQLAlchemy |
| Redis | 3 | 当前项目已有 Redis 缓存降级逻辑，但本批截图未高频出现 |
| Linux | 2 | AI Agent 和测开样本都出现 Linux/操作系统基础，部署和排障证据不足 |
| Git | 3 | AI Agent / 全栈 / 测开都需要协作和版本管理；项目已有 Git 管理 |
| RESTful API | 4 | 当前项目已有完整 FastAPI CRUD 和 JD Analysis API |
| 单元测试 / 接口测试 | 4 | 4 条测开 JD 明确要求自动化测试、pytest/API/UI/性能测试；当前项目有 pytest 基础证据 |
| Python | 3 | 多个 AI Agent 和测开 JD 明确要求 Python；当前项目可支撑 |
| FastAPI | 4 | 项目主技术栈，可作为全栈 + Agent 的后端 API 底座 |
| LLM API | 3 | 项目已有 OpenAI-compatible 调用、审计和测试 |
| Prompt | 3 | 项目已有 prompt 文件和 Agent/RAG 场景 |
| RAG | 3 | 当前截图未直接要求 RAG，但可作为 AI 应用加分项 |
| Agent | 3 | 多个真实 JD 高频出现；当前项目已有 ReAct Agent，但缺 Dify/扣子/n8n 实操 |
| TypeScript | 1 | AI Agent 实习生明确要求；全栈 + Agent 主线需要补最小证据 |
| Dify / 扣子 / n8n | 1 | 多个 JD 提到或要求，当前缺可展示工作流 |
| LangChain | 1 | AI Agent 工程/实习 JD 加分或优先，当前项目未使用 |
| README / 项目展示 | 4 | README 较完整，本次补了求职闭环和 JD Analysis |
| 自动化测试 / 质量工程 | 4 | 当前项目有 pytest、TestClient、mock、覆盖率，但还缺专门的测试证据文档 |

## 三、Top 10 能力缺口

| 缺口 | 为什么 JD 需要 | 现在缺什么 | 项目补证据方式 | 最小可完成任务 |
|---|---|---|---|---|
| Dify/扣子/n8n 工作流 | 多个 AI Agent JD 直接点名 | 只有代码 Agent，缺平台工作流证据 | 做一个“JD 分析 → 缺口建议”的 Dify/扣子流程 | 输出流程截图和 README |
| TypeScript/API 集成 | AI Agent 实习生要求 TS + Python | 当前项目纯 Python 后端 | 写一个最小 TS 调用 `/jd-analysis/analyze` 示例 | `docs/career/ts_api_demo.md` |
| LangChain/Agent 框架认知 | 华为/AI Agent 岗提到 LangChain、AutoGPT | 当前是手写 ReAct，没对比框架 | 写框架对比和为什么当前先手写 | `docs/architecture/agent_framework_notes.md` |
| Function Calling / Multi-Agent / Memory | 工程师岗强调 Agent 机制 | 当前 Agent 工具调用简单，Memory 不强 | 文档解释当前工具白名单和后续 Memory 设计 | 增加 Agent 机制说明 |
| Java/Spring 项目证据 | Java 岗明确要求 Spring MVC/Boot/Cloud | 当前不是 Java 项目 | 后续单独补 Spring Boot mini CRUD | 1 个表 CRUD + 测试 + README |
| Linux 系统编程/部署 | AI Agent 工程师样本要求 Linux | 只具备基础部署使用 | 补 Docker/Linux 启动、日志排查记录 | 写手动部署验证日志 |
| 个人作品展示 | TapTap/AI Agent 样本强调作品 | 项目已有但展示还可更面试化 | README 首页突出 Demo 和接口示例 | 补 Swagger/接口截图或 curl 示例 |
| AI 产品/业务落地表达 | 多个岗位看重业务场景 | 技术描述多，业务闭环弱 | 用 `docs/career` 展示 JD 到项目补强闭环 | 更新简历 bullet |
| 前端 React/Vue | AI Agent 实习生加分项，也是全栈入口 | 当前缺前端证据 | 做最小页面调用 JD Analysis API | 用最小 demo 补主线证据 |
| 测试自动化证据包装 | 4 条测开 JD 明确要求 pytest/API 自动化/测试工具链 | 当前测试代码有了，但缺面试官可快速阅读的证据页 | 新增 `testing_evidence.md`，列测试范围、mock、覆盖率和 JD 对应关系 | 完成测试证据文档 |

## 四、项目改造建议

- 主线调整为 `全栈 + Agent 提效`：后端 API 是底座，TypeScript/React/Vue 是入口，Agent/工作流是提效亮点。
- 第二能力标签调整为 `测试自动化 / 质量工程`：它不是替代主线，而是证明你能稳定交付全栈 Agent 工具。
- 保持现有 FastAPI 后端，不为了某个 JD 临时改成 Spring Boot。
- Java 岗用单独 mini 项目补证据，不建议把当前项目强行改 Java。
- JD Analysis 关键词已扩展到真实截图中出现的 Dify、扣子、n8n、LangChain、TypeScript、Spring Cloud 等。
- 下一步最小增量不是复杂 RAG，而是把“最小全栈入口 + 测试证据页 + Dify/扣子工作流”补成作品证据。

## 五、下一步任务拆分

### Phase 1：文档和求职表格

- 已完成：13 条真实 JD 整理、分析表、技能矩阵、差距报告。
- 待补：把测开 JD 对应到项目测试证据，形成可投递表达。

### Phase 2：后端核心接口

- 已完成：`/api/v1/jd-analysis/analyze` 规则版接口。
- 已增强：关键词覆盖真实 JD 中的 AI Agent、Dify、LangChain、TypeScript、Spring 系列等词。

### Phase 3：测试、README、简历描述

- 已完成：JD Analysis 核心测试。
- 待补：根据真实样本重写“全栈 + Agent + 测试自动化”的简历版本。

## 建议修改的文件列表

- `docs/career/jd_samples.md`
- `docs/career/jd_analysis_table.md`
- `docs/career/skill_gap_matrix.md`
- `docs/career/weekly_action_plan.md`
- `docs/career/resume_bullets_draft.md`
- `docs/career/final_resume_evidence.md`
- `docs/career/testing_evidence.md`
- `src/services/jd_analysis.py`
- `tests/test_jd_analysis.py`

## 暂时不建议做的事情

- 不建议立即做复杂前端；只做最小全栈入口。
- 不建议把当前 FastAPI 项目重写成 Java。
- 不建议硬投 AI Agent 算法/工程师深水岗位，除非补 Linux、C++、RAG、知识图谱、MCP/A2A、Memory、Function Calling 等深层证据。
- 不建议把产品经理岗位当作主线，它更适合作为 AI 产品理解参考。

## 下一次应该交给 Codex 执行的任务

基于真实 JD，补三个轻量证据：`docs/career/testing_evidence.md` 已记录测试自动化证据；下一步再补 `docs/career/agent_workflow_evidence.md` 和一个 TypeScript/React/Vue 最小 API 调用示例。
