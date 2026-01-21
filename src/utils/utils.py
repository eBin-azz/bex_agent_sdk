import json
from typing import Any, Dict
from datetime import datetime


def format_tool_result(result: Any) -> str:
    """格式化工具执行结果"""
    if isinstance(result, (dict, list)):
        return json.dumps(result, indent=2, ensure_ascii=False)
    return str(result)


def log_message(role: str, content: str):
    """日志记录"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}] {role.upper()}: {content}")


def validate_tool_input(input_data: Dict, required_params: list) -> bool:
    """验证工具输入参数"""
    for param in required_params:
        if param not in input_data:
            raise ValueError(f"Missing required parameter: {param}")
    return True
