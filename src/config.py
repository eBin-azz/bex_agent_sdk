"""
应用配置模块
统一管理所有配置项
"""

import os
from typing import Optional

class Config:
    """应用配置类"""
    
    # API 配置
    API_KEY = os.environ.get('WQ_API_KEY', 'default_api_key')
    API_BASE_URL = 'https://wanqing-api.corp.kuaishou.com/api/gateway/v1/endpoints'
    
    # 模型配置
    MODEL = "ep-xk906h-1768207433252534583"
    MAX_TOKENS = 16388
    TEMPERATURE = 1.0
    
    # 系统提示
    SYSTEM_PROMPT = "You are a helpful AI assistant."
    
    # Flask 配置
    FLASK_DEBUG = True
    FLASK_HOST = '0.0.0.0'
    FLASK_PORT = 5000
    
    @classmethod
    def validate(cls):
        """验证配置"""
        if not cls.API_KEY or cls.API_KEY == 'default_api_key':
            raise ValueError("API_KEY 未设置，请设置环境变量 WQ_API_KEY")
    
    @classmethod
    def get_openai_config(cls) -> dict:
        """获取 OpenAI 客户端配置"""
        return {
            'base_url': cls.API_BASE_URL,
            'api_key': cls.API_KEY
        }