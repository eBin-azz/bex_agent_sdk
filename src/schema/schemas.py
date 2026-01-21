from typing import Any, Dict, List, Optional, Literal
from dataclasses import dataclass, field
from enum import Enum


class MessageRole(str, Enum):
    USER = "user"
    ASSISTANT = "assistant"


class StopReason(str, Enum):
    END_TURN = "end_turn"
    MAX_TOKENS = "max_tokens"
    TOOL_USE = "tool_use"
    STOP_SEQUENCE = "stop_sequence"


@dataclass
class ToolParameter:
    """工具参数定义"""
    type: str
    description: str
    enum: Optional[List[str]] = None
    required: bool = False


@dataclass
class ToolDefinition:
    """工具定义"""
    name: str
    description: str
    parameters: Dict[str, ToolParameter]


@dataclass
class Message:
    """消息对象"""
    role: MessageRole
    content: str


@dataclass
class ToolUse:
    """工具使用请求"""
    id: str
    name: str
    input: Dict[str, Any]


@dataclass
class ToolResult:
    """工具执行结果"""
    tool_use_id: str
    content: str
    is_error: bool = False


@dataclass
class AgentResponse:
    """Agent 响应"""
    content: List[Dict[str, Any]]
    stop_reason: StopReason
    usage: Dict[str, int]
    tool_uses: List[ToolUse] = field(default_factory=list)
