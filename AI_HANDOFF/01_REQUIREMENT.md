# 01_REQUIREMENT — GPT 项目审计 + Claude Code 执行修复

## 原始需求

让 GPT 审查 `internship-tracker-api` GitHub 项目，找出求职展示缺口，
产出可执行的修复任务单，由 Claude Code 执行修复。

## 业务背景

- 项目：`internship-tracker-api` (GitHub: wsc0796)
- 当前状态：Phase 9 完成，81 测试，90% 覆盖率，10 个路由模块
- 用户目标：Python 后端 / AI 应用开发 / 测试开发 实习生
- 用户画像：江西农大软工大二下，Java 主技能，此项目为 Python+AI 差异化项目

## 用户视角

在 GitHub 上展示一个专业的、面试官看了想约面试的项目。

## 边界问题

- 必须支持：修复影响项目可信度的 P0 问题
- 建议修复：P1 专业化问题
- 可选改进：P2 锦上添花
- 不确定点：GPT 可能发现额外问题 → 以 GPT 判断为准

## 工作流

```text
Claude 生成审计报告 (GPT_AUDIT_BRIEF.md)
  → 用户发送给 GPT
    → GPT 审查 + 产出任务单
      → 用户带回给 Claude Code
        → Claude Code 执行每个任务
          → 记录到 04_REVIEW.md
            → git commit + push
```
