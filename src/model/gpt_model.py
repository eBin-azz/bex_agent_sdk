from openai import OpenAI
from src.config import Config
from src.model.base_model import BaseModel
from src.schema.schemas import Message, MessageRole


class GPTModel(BaseModel):

    def __init__(
            self,
            api_key: str = None,
            model: str = "ep-es8rxg-1768914926298743299",
            max_completion_tokens: int = 16388,
            temperature: float = 1.0,
            system_prompt: str = None
    ):
        """初始化 GPT Model"""
        # 使用配置默认值
        self.max_completion_tokens = max_completion_tokens
        model = model or "ep-es8rxg-1768914926298743299"
        temperature = temperature or Config.TEMPERATURE
        system_prompt = system_prompt or Config.SYSTEM_PROMPT
        api_key = api_key or Config.API_KEY

        super().__init__(api_key, model, max_completion_tokens, temperature, system_prompt)

        # 初始化 OpenAI 客户端
        self.client = OpenAI(
            base_url=Config.API_BASE_URL,
            api_key=self.api_key
        )

    def _get_client(self) -> OpenAI:
        """获取 API 客户端"""
        return self.client

    def chat(self, user_message: str) -> str:
        """发送消息并获取响应"""
        self.conversation_history.append(
            Message(role=MessageRole.USER, content=user_message)
        )

        # 格式化消息
        api_messages = self._format_messages_for_api()
        tools = self.tool_registry.to_claude_tools()  # GPT也可以使用相同的工具格式

        kwargs = {
            "model": self.model,
            "max_completion_tokens": self.max_completion_tokens,
            "temperature": self.temperature,
            "messages": api_messages
        }
        if tools:
            kwargs["tools"] = tools

        # 调用 API 获取响应
        response = self.client.chat.completions.create(**kwargs)

        response_content = response.choices[0].message.content
        # 添加助手响应到历史
        self.conversation_history.append(Message(role=MessageRole.ASSISTANT, content=response_content))

        return response_content

    def stream_chat(self, user_message: str):
        """流式对话"""
        self.conversation_history.append(
            Message(role=MessageRole.USER, content=user_message)
        )

        api_messages = self._format_messages_for_api()
        tools = self.tool_registry.to_claude_tools()

        kwargs = {
            "model": self.model,
            "max_completion_tokens": self.max_completion_tokens,
            "temperature": self.temperature,
            "messages": api_messages
        }
        if tools:
            kwargs["tools"] = tools

        # 使用流式API
        stream = self.client.chat.completions.create(
            **kwargs,
            stream=True
        )

        # 收集完整的响应内容
        full_response = ""
        for chunk in stream:
            if chunk.choices and chunk.choices[0].delta and chunk.choices[0].delta.content:
                content = chunk.choices[0].delta.content
                full_response += content
                yield content
        
        # 将完整的助手响应添加到对话历史
        self.conversation_history.append(
            Message(role=MessageRole.ASSISTANT, content=full_response)
        )
        print(self.conversation_history)
