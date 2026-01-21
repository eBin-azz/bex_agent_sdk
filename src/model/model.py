from typing import Optional, Union
from src.model.claude_model import ClaudeModel
from src.model.gpt_model import GPTModel
from src.config import Config


class Model:
    """Model工厂类，用于创建不同类型的模型实例"""
    
    # 支持的模型类型
    SUPPORTED_MODELS = ['claude', 'gpt']
    
    @staticmethod
    def create(
        model_type: str = 'claude',
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        system_prompt: Optional[str] = None
    ) -> Union[ClaudeModel, GPTModel]:
        """
        根据模型类型创建模型实例
        
        Args:
            model_type: 模型类型，支持 'claude' 和 'gpt'
            api_key: API密钥，默认使用配置文件中的值
            model: 模型名称，默认使用配置文件中的值
            max_tokens: 最大token数，默认使用配置文件中的值
            temperature: 温度参数，默认使用配置文件中的值
            system_prompt: 系统提示，默认使用配置文件中的值
            
        Returns:
            模型实例（ClaudeModel 或 GPTModel）
            
        Raises:
            ValueError: 当model_type不被支持时
        """
        if model_type not in Model.SUPPORTED_MODELS:
            raise ValueError(f"不支持的模型类型: {model_type}. 支持的类型: {Model.SUPPORTED_MODELS}")
        
        if model_type == 'claude':
            return ClaudeModel(
                api_key=api_key or Config.API_KEY,
                model=model or Config.MODEL,
                max_tokens=max_tokens or Config.MAX_TOKENS,
                temperature=temperature or Config.TEMPERATURE,
                system_prompt=system_prompt or Config.SYSTEM_PROMPT
            )
        elif model_type == 'gpt':
            return GPTModel(
                api_key=api_key or Config.API_KEY,
                model=model or "ep-es8rxg-1768914926298743299",  # GPT模型的默认模型号
                max_completion_tokens=max_tokens or Config.MAX_TOKENS,
                temperature=temperature or Config.TEMPERATURE,
                system_prompt=system_prompt or Config.SYSTEM_PROMPT
            )
