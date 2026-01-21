from typing import Callable, Dict, Any, List
from src.schema.schemas import ToolDefinition, ToolParameter
import inspect
from functools import wraps


class ToolRegistry:
    """工具注册中心"""

    def __init__(self):
        self._tools: Dict[str, Callable] = {}
        self._definitions: Dict[str, ToolDefinition] = {}

    def register(
            self,
            name: str = None,
            description: str = None,
            parameters: Dict[str, ToolParameter] = None
    ):
        """工具注册装饰器"""

        def decorator(func: Callable):
            tool_name = name or func.__name__
            tool_desc = description or func.__doc__ or "No description"

            # 自动从函数签名提取参数
            if parameters is None:
                sig = inspect.signature(func)
                tool_params = {}
                for param_name, param in sig.parameters.items():
                    annotation = param.annotation
                    param_type = self._get_json_type(annotation)
                    tool_params[param_name] = ToolParameter(
                        type=param_type,
                        description=f"Parameter {param_name}",
                        required=param.default == inspect.Parameter.empty
                    )
            else:
                tool_params = parameters

            # 存储工具和定义
            self._tools[tool_name] = func
            self._definitions[tool_name] = ToolDefinition(
                name=tool_name,
                description=tool_desc,
                parameters=tool_params
            )

            @wraps(func)
            def wrapper(*args, **kwargs):
                return func(*args, **kwargs)

            return wrapper

        return decorator

    def _get_json_type(self, python_type) -> str:
        """将 Python 类型转换为 JSON Schema 类型"""
        type_mapping = {
            int: "integer",
            float: "number",
            str: "string",
            bool: "boolean",
            list: "array",
            dict: "object"
        }
        return type_mapping.get(python_type, "string")

    def get_tool(self, name: str) -> Callable:
        """获取工具函数"""
        return self._tools.get(name)

    def get_definition(self, name: str) -> ToolDefinition:
        """获取工具定义"""
        return self._definitions.get(name)

    def get_all_definitions(self) -> List[ToolDefinition]:
        """获取所有工具定义"""
        return list(self._definitions.values())

    def execute(self, name: str, **kwargs) -> Any:
        """执行工具"""
        tool = self.get_tool(name)
        if tool is None:
            raise ValueError(f"Tool '{name}' not found")
        return tool(**kwargs)

    def to_claude_tools(self) -> List[Dict[str, Any]]:
        """转换为 Claude API 格式的工具定义"""
        tools = []
        for definition in self.get_all_definitions():
            properties = {}
            required = []

            for param_name, param in definition.parameters.items():
                properties[param_name] = {
                    "type": param.type,
                    "description": param.description
                }
                if param.enum:
                    properties[param_name]["enum"] = param.enum
                if param.required:
                    required.append(param_name)

            tools.append({
                "name": definition.name,
                "description": definition.description,
                "input_schema": {
                    "type": "object",
                    "properties": properties,
                    "required": required
                }
            })

        return tools

