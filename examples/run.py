#!/usr/bin/env python3
"""
快速启动脚本
"""

import os
import sys
from flask import Flask

# 添加 src 目录到 Python 路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

# 导入主应用
from app import app

if __name__ == '__main__':
    # 检查环境变量
    if not os.environ.get('WQ_API_KEY'):
        print("⚠️  警告: 未设置 WQ_API_KEY 环境变量")
        print("请设置环境变量: export WQ_API_KEY='your_api_key'")
        print("或者在代码中直接设置 API 密钥")
    
    print("🚀 启动 Claude AI 聊天应用...")
    print("📱 访问: http://localhost:5000")
    print("按 Ctrl+C 停止服务")
    
    app.run(debug=True, host='0.0.0.0', port=5000)