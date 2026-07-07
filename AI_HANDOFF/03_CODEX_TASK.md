# CODEX_TASK — internship-tracker-api GPT 审计修复任务单

> 来源：GPT（技术面试官 + 代码审查员视角）二次审计
> 执行：Claude Code
> 日期：2026-07-07

## 任务总览

P0（立即修）：任务 1-4 — GitHub 同步 + README + About + CI
P1（专业修复）：任务 5-10 — 依赖清理 + 元数据 + gitignore + 安全 + CORS
P2（锦上添花）：任务 11-14 — Redis单测 + API版本 + 面试入口 + 限流

## 任务 1：同步公开 GitHub 版本
- 目标：本地完整成果全部提交并推送到 origin/main
- 影响文件：全仓库
- 禁止：不 force push，不删除迁移文件
- 验收：git status clean，GitHub 能看到 docs/，commits 不只有 1 个

## 任务 2：修正 README 展示信息
- 目标：README 包含 JD Analysis、CI badge、真实测试数、docs/career 链接
- 影响文件：README.md
- 禁止：不夸大未完成能力
- 验收：badge 绿色，测试数与实际一致

## 任务 3：补 GitHub About 信息
- 目标：description + topics
- 影响位置：GitHub 仓库 About 区域（gh CLI 操作）
- 验收：GitHub 右侧显示完整

## 任务 4：确认 GitHub Actions 绿色
- 目标：CI 通过（ruff + pytest + coverage 80%）
- 验收：GitHub Actions 最新 run 显示绿色

## 任务 5：清理 requirements 重复依赖
- 影响文件：requirements.txt
- 禁止：不升级版本
- 验收：httpx 只出现一次

## 任务 6：补 pyproject 项目元数据
- 影响文件：pyproject.toml
- 禁止：不删除现有 pytest 配置
- 验收：[project] 段包含 name/version/description/authors

## 任务 7：补全 .gitignore
- 影响文件：.gitignore
- 禁止：不移除现有忽略项
- 验收：IDE/OS/Python tooling 文件被忽略

## 任务 8：AI 调用日志默认脱敏
- 影响文件：job_matching_service.py, ai_call_log 相关, .env.example
- 禁止：不改变 AI 匹配接口响应结构
- 验收：默认不记录完整简历正文

## 任务 9：LLM_API_KEY 缺失时返回明确错误
- 影响文件：config.py, llm_client.py, ai/rag/agent routes
- 禁止：不影响 CRUD 启动
- 验收：未配置 key 时返回 503 + 清晰错误码

## 任务 10：增加 CORS allowlist 配置
- 影响文件：main.py, config.py, .env.example
- 禁止：不使用 allow_origins=["*"]
- 验收：默认允许 Vite dev server

## 任务 11：补 Redis 客户端单元测试
- 影响文件：tests/test_redis_client.py
- 验收：覆盖可用/不可用/降级三种情况

## 任务 12：补 API 版本策略文档
- 影响文件：docs/architecture/api_versioning.md
- 验收：README 有链接

## 任务 13：增加面试展示入口文档
- 影响文件：docs/career/final_resume_evidence.md, README.md
- 验收：3 条 bullet + 3 个可深讲模块

## 任务 14（可选）：README 增加求职展示建议
- 禁止：不堆砌虚假数据
