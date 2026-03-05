"""
测试流式调用 API 脚本
"""
import requests
import json
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def test_stream_api(url: str = "http://127.0.0.1:5000/api/agent/stream", query: str = None):
    """
    测试流式调用 API

    Args:
        url: API 地址
        query: 要发送的查询内容
    """
    if query is None:
        query = "你好，请自我介绍一下"

    logger.info(f"发送请求: {query}")
    logger.info(f"API 地址: {url}")

    headers = {
        "Content-Type": "application/json",
    }

    data = {
        "query": query
    }

    try:
        # 发送 POST 请求，启用流式响应
        response = requests.post(url, headers=headers, json=data, stream=True)

        if response.status_code == 200:
            logger.info("连接成功，开始接收流式响应...")

            chunk_count = 0

            # 逐行读取响应
            for line in response.iter_lines(decode_unicode=True):
                if line:
                    # SSE 格式: data: {"chunk": "..."}
                    if line.startswith("data: "):
                        try:
                            # 解析 JSON 数据
                            data_str = line[6:]  # 去掉 "data: " 前缀
                            chunk_data = json.loads(data_str)
                            chunk = chunk_data.get("chunk", "")
                            if chunk:
                                print(chunk, end="", flush=True)
                                chunk_count += 1
                        except json.JSONDecodeError:
                            logger.warning(f"无法解析的数据: {line}")
                    elif line.startswith(": "):
                        # SSE 注释行，跳过
                        pass
                    else:
                        logger.warning(f"未知的响应格式: {line}")

            print()  # 换行
            logger.info(f"流式响应完成！共收到 {chunk_count} 个 chunk")
        else:
            logger.error(f"请求失败，状态码: {response.status_code}")
            logger.error(f"响应内容: {response.text}")

    except requests.exceptions.ConnectionError:
        logger.error("无法连接到服务器，请确保 Flask 服务正在运行")
        logger.info("运行命令: python app.py")
    except requests.exceptions.Timeout:
        logger.error("请求超时")
    except Exception as e:
        logger.error(f"错误: {e}")


def test_sync_api(url: str = "http://127.0.0.1:5000/api/agent", query: str = None):
    """
    测试同步调用 API

    Args:
        url: API 地址
        query: 要发送的查询内容
    """
    if query is None:
        query = "你好，请计算 25 + 37"

    logger.info(f"发送请求: {query}")
    logger.info(f"API 地址: {url}")

    headers = {
        "Content-Type": "application/json",
    }

    data = {
        "query": query
    }

    try:
        response = requests.post(url, headers=headers, json=data)

        if response.status_code == 200:
            result = response.json()
            logger.info(f"响应: {result.get('response', '')}")
            logger.info(f"状态: {result.get('status', '')}")
        else:
            logger.error(f"请求失败，状态码: {response.status_code}")
            logger.error(f"响应内容: {response.text}")

    except Exception as e:
        logger.error(f"错误: {e}")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="测试 LangChain Agent API")
    parser.add_argument("--url", default="http://127.0.0.1:5000", help="服务器地址")
    parser.add_argument("--query", help="要发送的查询内容")
    parser.add_argument("--sync", action="store_true", help="测试同步 API")
    parser.add_argument("--direct", action="store_true", help="测试直接流式 API (绕过 Agent)")

    args = parser.parse_args()

    base_url = args.url.rstrip("/")

    query = "介绍一下你自己"

    if args.sync:
        # 测试同步 API
        test_sync_api(
            url=f"{base_url}/api/agent",
            query=args.query or query
        )
    elif args.direct:
        # 测试直接流式 API（用于调试）
        test_stream_api(
            url=f"{base_url}/api/agent/stream/direct",
            query=args.query or query
        )
    else:
        # 测试流式 API（默认）
        test_stream_api(
            url=f"{base_url}/api/agent/stream",
            query=args.query or query
        )

    logger.info("-" * 50)
