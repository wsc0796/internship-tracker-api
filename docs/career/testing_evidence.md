# 测试自动化 / 质量工程证据

## 定位

测试自动化不是主线替代，而是“全栈 + Agent 提效”的工程质量证明。新增 JD 中有 4 条测试开发相关岗位，说明 API 自动化、单元测试、测试工具链和稳定性交付可以作为第二能力标签。

## 对应 JD

| JD | 方向 | 高频要求 | 当前项目证据 | 缺口 |
|---|---|---|---|---|
| JD-010 华为 软件开发/测试工程师 | test_dev / java_backend | Java/Python、自动化测试用例、测试脚本、质量交付 | pytest + TestClient 覆盖核心 API | Java 自动化框架证据不足 |
| JD-011 测试开发（单元测试方向） | test_development | 单元测试、自动化测试工具、性能调优、文档 | 核心服务和接口测试、覆盖率门禁 | 单元测试框架搭建和性能调优证据不足 |
| JD-012 PingCAP 测试开发实习生 | test_development | API/UI/性能自动化、pytest、LLM 工具经验、稳定性 | FastAPI API 测试、LLM mock、Redis 降级测试 | UI 自动化、性能测试、云平台测试经验不足 |
| JD-013 测试开发实习生（安全方向） | test_development | Python/Java/Go/JS、自动化测试、安全评估、JMeter | Python 后端测试、接口测试 | 安全评估、JMeter、网络安全知识不足 |

## 当前项目已有证据

- 使用 `pytest` 作为测试框架。
- 使用 FastAPI `TestClient` 做接口测试。
- 使用内存 SQLite 和 dependency override 隔离数据库。
- 对 LLM / Redis 等外部依赖使用 mock 或降级验证。
- 覆盖 Jobs、Applications、Companies、Resumes、Knowledge、RAG、Agent、JD Analysis 等核心模块。
- 当前验证结果：`81 passed`，总覆盖率 `90.23%`。

## 可以写进简历的表达

- 使用 pytest + FastAPI TestClient 为实习投递管理与 JD 分析后端编写自动化接口测试，覆盖 CRUD、状态流转、AI mock、RAG、Agent 和 JD Analysis 核心路径。
- 对 LLM 与 Redis 等外部依赖进行 mock 或降级验证，保证测试不依赖真实外部服务。
- 通过覆盖率门禁验证核心逻辑稳定性，当前测试结果为 81 passed，覆盖率 90.23%。

## 暂时不能写的表达

- 不能写熟练 UI 自动化测试。
- 不能写熟练 JMeter / 压力测试。
- 不能写熟悉 testNG 或 Java 自动化测试框架。
- 不能写有安全评估平台测试经验。

## 下一步最小补强

1. 为 `/api/v1/jd-analysis/analyze` 补一组 curl 示例和异常输入说明。
2. 增加一份手动测试清单：正常 JD、空 JD、技能不匹配、AI Agent JD、测试开发 JD。
3. 后续如要投 PingCAP / 安全测开，可补一个简单 API 压测记录或 JMeter 学习记录。
