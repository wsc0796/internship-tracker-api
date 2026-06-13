from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field

from src.agent.tool_registry import ToolSpec
from src.ai.llm_client import chat_completion

_PROMPT_PATH = Path(__file__).parent / "prompts" / "react_system.txt"


class ToolCallOutput(BaseModel):
    type: str = Field(default="tool_call")
    reasoning_summary: str = ""
    tool: str = ""
    arguments: dict = Field(default_factory=dict)


class FinalOutput(BaseModel):
    type: str = Field(default="final")
    reasoning_summary: str = ""
    answer: str = ""


class AgentResult(BaseModel):
    answer: str
    iterations: int
    tools_called: list[str]


def _build_system_prompt(tools: dict[str, ToolSpec]) -> str:
    template = _PROMPT_PATH.read_text(encoding="utf-8")
    tool_lines: list[str] = []
    for name, spec in tools.items():
        fields = spec.args_model.model_json_schema().get("properties", {})
        tool_lines.append(f"  - {name}: {spec.description}")
        tool_lines.append(f"    Parameters: {json.dumps(fields, ensure_ascii=False)}")
    return template.format(tool_descriptions="\n".join(tool_lines))


def _make_observation(tool_name: str, result: Any) -> str:
    return f"Tool [{tool_name}] returned: {json.dumps(result, ensure_ascii=False, default=str)}"


def react_loop(
    *,
    user_message: str,
    tools: dict[str, ToolSpec],
    max_iterations: int = 5,
) -> AgentResult:
    system_prompt = _build_system_prompt(tools)
    messages: list[dict] = [{"role": "user", "content": user_message}]
    tools_called: list[str] = []
    call_history: list[tuple[str, str]] = []

    for iteration in range(1, max_iterations + 1):
        raw = chat_completion(
            system_prompt=system_prompt,
            user_prompt=messages[-1]["content"]
            if len(messages) == 1
            else json.dumps(messages, ensure_ascii=False),
        )

        parsed: dict = {}
        try:
            parsed = json.loads(raw)
        except json.JSONDecodeError:
            return AgentResult(
                answer="Agent 内部错误：无法解析 LLM 输出。",
                iterations=iteration,
                tools_called=tools_called,
            )

        msg_type = parsed.get("type", "")

        if msg_type == "final":
            FinalOutput.model_validate(parsed)
            return AgentResult(
                answer=parsed.get("answer", ""),
                iterations=iteration,
                tools_called=tools_called,
            )

        if msg_type == "tool_call":
            tool_name = parsed.get("tool", "")
            if tool_name not in tools:
                messages.append(
                    {
                        "role": "tool",
                        "content": f"Unknown tool: {tool_name}. Available: {list(tools.keys())}",
                    }
                )
                continue

            args = parsed.get("arguments", {})
            try:
                args_model = tools[tool_name].args_model
                validated_args = args_model.model_validate(args)
            except Exception:
                messages.append(
                    {
                        "role": "tool",
                        "content": f"Invalid arguments for {tool_name}: {args}",
                    }
                )
                continue

            call_key = (tool_name, json.dumps(args, sort_keys=True))
            if call_history.count(call_key) >= 2:
                return AgentResult(
                    answer="检测到重复工具调用，已停止。",
                    iterations=iteration,
                    tools_called=tools_called,
                )

            call_history.append(call_key)
            tools_called.append(tool_name)

            try:
                result = tools[tool_name].function(**validated_args.model_dump())
            except Exception as exc:
                result = f"Error: {exc}"

            observation = _make_observation(tool_name, result)
            messages.append({"role": "tool", "content": observation})

    return AgentResult(
        answer="已达到最大迭代次数，请缩小问题范围后重试。",
        iterations=max_iterations,
        tools_called=tools_called,
    )
