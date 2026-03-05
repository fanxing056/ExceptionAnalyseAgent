"""
Flask 应用 - LangChain Agent API
"""
import os
import json
import logging
from flask import Flask, request, jsonify, Response, stream_with_context
from dotenv import load_dotenv
from agent.agent import get_agent

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Configuration
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key')


# ====================
# API Routes
# ====================

@app.route('/api/hello', methods=['GET'])
def hello():
    """基础示例 API"""
    return jsonify({
        'message': 'Hello, World!',
        'status': 'success'
    })


@app.route('/api/agent', methods=['POST'])
def agent_invoke():
    """
    同步调用 Agent API

    Request Body:
        {
            "query": "用户问题",
            "chat_history": []  // 可选，聊天历史
        }

    Response:
        {
            "response": "Agent 的回答",
            "status": "success"
        }
    """
    try:
        data = request.get_json() or {}
        query = data.get('query', '')
        chat_history = data.get('chat_history', [])

        if not query:
            return jsonify({'error': 'Query is required'}), 400

        agent = get_agent()
        response = agent.invoke(query, chat_history)

        return jsonify({
            'response': response,
            'status': 'success'
        })

    except Exception as e:
        return jsonify({
            'error': str(e),
            'status': 'error'
        }), 500


@app.route('/api/agent/stream', methods=['POST'])
def agent_stream():
    """
    流式调用 Agent API

    Request Body:
        {
            "query": "用户问题",
            "chat_history": []  // 可选，聊天历史
        }

    Response:
        SSE (Server-Sent Events) 流式响应
        每个事件格式: data: {"chunk": "响应片段"}
    """
    try:
        data = request.get_json() or {}
        query = data.get('query', '')
        chat_history = data.get('chat_history', [])

        if not query:
            return jsonify({'error': 'Query is required'}), 400

        agent = get_agent()

        def generate():
            """生成流式响应 - 使用官方文档方式"""
            for chunk in agent.stream(query, chat_history):
                # chunk 是从 agent.stream 返回的文本片段
                data_json = json.dumps({"chunk": chunk}, ensure_ascii=False)
                yield f"data: {data_json}\n\n"

        return Response(
            stream_with_context(generate()),
            mimetype='text/event-stream',
            headers={
                'Cache-Control': 'no-cache',
                'Connection': 'keep-alive',
                'X-Accel-Buffering': 'no',  # 禁用 Nginx 缓冲
            }
        )

    except Exception as e:
        return jsonify({
            'error': str(e),
            'status': 'error'
        }), 500


@app.route('/api/agent/stream', methods=['OPTIONS'])
def agent_stream_options():
    """OPTIONS 预检请求处理"""
    response = Response()
    response.headers['Access-Control-Allow-Origin'] = '*'
    response.headers['Access-Control-Allow-Methods'] = 'POST, OPTIONS'
    response.headers['Access-Control-Allow-Headers'] = 'Content-Type'
    return response


@app.route('/api/agent/stream/direct', methods=['POST'])
def agent_stream_direct():
    """
    直接使用 LLM 进行流式调用（测试用）

    Request Body:
        {
            "query": "用户问题"
        }

    Response:
        SSE (Server-Sent Events) 流式响应
    """
    try:
        data = request.get_json() or {}
        query = data.get('query', '')

        if not query:
            return jsonify({'error': 'Query is required'}), 400

        agent = get_agent()

        def generate():
            """生成流式响应"""
            for chunk in agent.stream_direct(query):
                data_json = json.dumps({"chunk": chunk}, ensure_ascii=False)
                yield f"data: {data_json}\n\n"

        return Response(
            stream_with_context(generate()),
            mimetype='text/event-stream',
            headers={
                'Cache-Control': 'no-cache',
                'Connection': 'keep-alive',
                'X-Accel-Buffering': 'no',
            }
        )

    except Exception as e:
        return jsonify({
            'error': str(e),
            'status': 'error'
        }), 500


# ====================
# Error Handlers
# ====================

@app.errorhandler(404)
def not_found(error):
    """处理 404 错误"""
    return jsonify({
        'error': 'Not Found',
        'message': 'The requested resource was not found'
    }), 404


@app.errorhandler(500)
def internal_error(error):
    """处理 500 错误"""
    return jsonify({
        'error': 'Internal Server Error',
        'message': 'Something went wrong on the server'
    }), 500


# ====================
# Main
# ====================

if __name__ == '__main__':
    host = os.getenv('FLASK_HOST', '127.0.0.1')
    port = int(os.getenv('FLASK_PORT', 5000))
    debug = os.getenv('FLASK_DEBUG', 'True') == 'True'

    logger.info('=' * 50)
    logger.info('LangChain Agent API Server')
    logger.info('=' * 50)
    logger.info(f'Server running on http://{host}:{port}')
    logger.info(f'Debug mode: {debug}')
    logger.info('Available endpoints:')
    logger.info('  GET  /api/hello          - 基础测试')
    logger.info('  POST /api/agent          - 同步调用 Agent')
    logger.info('  POST /api/agent/stream   - 流式调用 Agent')
    logger.info('=' * 50)

    app.run(host=host, port=port, debug=debug, threaded=True)
