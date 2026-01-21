import os
import sys
from flask import Flask, render_template, request, jsonify, Response
import json

from src.model.model import Model

# 初始化 Flask 应用
app = Flask(__name__)

# 存储当前模型实例和类型
current_model_type = 'claude'
agent = Model.create(model_type=current_model_type)

@app.route('/')
def index():
    """展示聊天界面"""
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    """处理用户输入并返回响应"""
    user_message = request.json.get('message')  # 获取用户发送的消息
    if not user_message:
        return jsonify({"error": "Message is required"}), 400

    # 使用 Agent 实例获取响应
    response_content = agent.chat(user_message)

    return jsonify({"response": response_content})

@app.route('/stream_chat', methods=['POST'])
def stream_chat():
    """流式聊天接口"""
    user_message = request.json.get('message')
    if not user_message:
        return jsonify({"error": "Message is required"}), 400

    def generate():
        try:
            # 使用 Agent 的流式接口
            for chunk in agent.stream_chat(user_message):
                # 生成 Server-Sent Events 格式的数据
                data = {
                    "content": chunk,
                    "type": "text"
                }
                yield f"data: {json.dumps(data)}\n\n"
            
            # 发送结束标记
            yield f"data: [DONE]\n\n"
            
        except Exception as e:
            # 如果出现错误，返回错误信息
            error_data = {
                "content": f"Error: {str(e)}",
                "type": "error"
            }
            yield f"data: {json.dumps(error_data)}\n\n"
            yield f"data: [DONE]\n\n"

    return Response(
        generate(),
        mimetype='text/event-stream',
        headers={
            'Cache-Control': 'no-cache',
            'Connection': 'keep-alive',
            'Access-Control-Allow-Origin': '*',
            'Access-Control-Allow-Headers': 'Content-Type',
        }
    )

@app.route('/switch_model', methods=['POST'])
def switch_model():
    """切换模型类型"""
    global agent, current_model_type
    
    model_type = request.json.get('model_type')
    if not model_type or model_type not in Model.SUPPORTED_MODELS:
        return jsonify({"error": "Invalid model type"}), 400
    
    try:
        # 创建新的模型实例
        agent = Model.create(model_type=model_type)
        current_model_type = model_type
        return jsonify({"success": True, "current_model": model_type})
    except Exception as e:
        return jsonify({"error": f"Failed to switch model: {str(e)}"}), 500

@app.route('/get_current_model', methods=['GET'])
def get_current_model():
    """获取当前模型类型"""
    return jsonify({"current_model": current_model_type})

@app.route('/clear_history', methods=['POST'])
def clear_history():
    """清除对话历史"""
    global agent
    try:
        agent.reset_conversation()
        return jsonify({"success": True, "message": "对话历史已清除"})
    except Exception as e:
        return jsonify({"error": f"清除历史失败: {str(e)}"}), 500

@app.route('/get_available_models', methods=['GET'])
def get_available_models():
    """获取可用模型列表"""
    return jsonify({"models": Model.SUPPORTED_MODELS})

if __name__ == '__main__':
    app.run(debug=True)
