from abc import ABC, abstractmethod
from typing import List, Dict, Any, Callable, Optional
from src.schema.schemas import Message, MessageRole, ToolUse, ToolResult
from src.skills.tools import ToolRegistry


class BaseModel(ABC):
    def __init__(
            self,
            api_key: str,
            model: str = "ep-xk906h-1768207433252534583",
            max_tokens: int = 16388,
            temperature: float = 1.0,
            system_prompt: Optional[str] = None
    ):
        """初始化 Model"""
        self.api_key = api_key
        self.model = model
        self.max_tokens = max_tokens
        self.temperature = temperature
        self.system_prompt = system_prompt or "You are a helpful AI assistant."

        self.tool_registry = ToolRegistry()
        self.conversation_history: List[Message] = []

    @abstractmethod
    def _get_client(self):
        ...

    def _format_messages_for_api(self) -> List[Dict[str, Any]]:
        """将内部消息格式转换为 API 格式"""
        return [{"role": msg.role.value, "content": msg.content} for msg in self.conversation_history]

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