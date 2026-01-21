from abc import ABC, abstractmethod
from typing import List, Dict, Any, Callable, Optional
from src.schema.schemas import Message, MessageRole, ToolUse, ToolResult
from src.skills.tools import ToolRegistry


class BaseAgent(ABC):
    """抽象 Agent 基类，定义 Agent 的核心接口"""

    def __init__(
        self,
        api_key: str,
        model: str = "ep-xk906h-1768207433252534583",
        max_tokens: int = 16388,
        temperature: float = 1.0,
        system_prompt: Optional[str] = None
    ):
        """初始化 Agent"""
        self.api_key = api_key
        self.model = model
        self.max_tokens = max_tokens
        self.temperature = temperature
        self.system_prompt = system_prompt or "You are a helpful AI assistant."
        
        self.tool_registry = ToolRegistry()
        self.conversation_history: List[Message] = []

    @abstractmethod
    def _get_client(self): ...

    def _format_messages_for_api(self) -> List[Dict[str, Any]]:
        """将内部消息格式转换为 API 格式"""
        return [{"role": msg.role.value, "content": msg.content} for msg in self.conversation_history]

    def _extract_tool_uses(self, content: List[Dict[str, Any]]) -> List[ToolUse]:
        """从响应内容中提取工具使用请求"""
        return [
            ToolUse(id=block["id"], name=block["name"], input=block["input"])
            for block in content
            if block.get("type") == "tool_use"
        ]

    def _execute_tools(self, tool_uses: List[ToolUse]) -> List[ToolResult]:
        """执行工具调用"""
        results = []
        for tool_use in tool_uses:
            try:
                result = self.tool_registry.execute(tool_use.name, **tool_use.input)
                results.append(ToolResult(tool_use_id=tool_use.id, content=str(result), is_error=False))
            except Exception as e:
                results.append(ToolResult(tool_use_id=tool_use.id, content=f"Error: {e}", is_error=True))
        return results

    def _add_tool_results_to_history(self, tool_results: List[ToolResult]):
        """将工具执行结果添加到对话历史"""
        content = [
            {"type": "tool_result", "tool_use_id": r.tool_use_id, "content": r.content, "is_error": r.is_error}
            for r in tool_results
        ]
        self.conversation_history.append(Message(role=MessageRole.USER, content=content))

    def register_tool(
        self,
        name: Optional[str] = None,
        description: Optional[str] = None,
        parameters: Optional[Dict] = None
    ):
        """注册工具的装饰器"""
        return self.tool_registry.register(name, description, parameters)

    def add_tool(self, func: Callable, name: Optional[str] = None, description: Optional[str] = None):
        """直接添加工具函数"""
        tool_name = name or func.__name__
        decorated = self.tool_registry.register(tool_name, description)(func)
        return decorated

    @abstractmethod
    def chat(self, user_message: str) -> str:
        """发送消息并获取响应"""
        pass

    @abstractmethod
    def stream_chat(self, user_message: str):
        """流式对话"""
        pass

    def reset_conversation(self):
        """重置对话历史"""
        self.conversation_history = []

    def get_conversation_history(self) -> List[Message]:
        """获取对话历史"""
        return self.conversation_history