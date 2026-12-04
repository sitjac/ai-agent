"""框架的工具抽象:Tool = 名称 + 描述 + 实现函数。

工具是 agent 的"能力单元",独立于 agent 类定义,可跨 agent 复用。
后续实现 LLM tool-calling,description 会作为工具说明发给模型。
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable


@dataclass
class Tool:
    name: str                       # 工具名(调用/标识用,通常 snake_case)
    description: str                # 一句话说明"做什么、何时用"
    func: Callable[..., Any]        # 实现函数,接收 **kwargs 调用

    def __call__(self, **kwargs) -> Any:
        return self.func(**kwargs)

    def __str__(self) -> str:
        return f"{self.name}: {self.description}"
