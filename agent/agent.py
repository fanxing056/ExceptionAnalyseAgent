"""
LangChain Agent 示例 - 基于官方文档风格
参考: https://python.langchain.com/docs/
"""
import os
import logging
from langchain.agents import create_agent
from langchain_openai import ChatOpenAI

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class ExampleAgent:
    """示例 Agent 类 - 使用官方文档风格"""

    def __init__(self, api_key: str = None, base_url: str = None, model_name: str = None, temperature: float = None):
        """
        初始化 Agent

        Args:
            api_key: OpenAI API Key
            base_url: OpenAI API Base URL
            model_name: 模型名称
            temperature: 温度参数
        """
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.base_url = base_url or os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
        self.model_name = model_name or os.getenv("MODEL_NAME", "gpt-4o-mini")
        self.temperature = temperature if temperature is not None else float(os.getenv("MODEL_TEMPERATURE", "0.7"))

        self.agent = None
        self.llm = None
        self._initialize()

    def _initialize(self):
        """初始化 Agent - 使用官方文档风格"""
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY is required")

        # 初始化 LLM
        self.llm = ChatOpenAI(
            model=self.model_name,
            api_key=self.api_key,
            base_url=self.base_url,
            temperature=self.temperature,
        )

        # 定义工具 - 官方文档风格
        def calculate(expression: str) -> str:
            """计算数学表达式。输入应该是一个数学表达式字符串，例如 '2 + 3 * 4'"""
            try:
                result = eval(expression)
                return str(result)
            except Exception as e:
                return f"计算错误: {str(e)}"

        # 使用官方文档风格的 create_agent
        self.agent = create_agent(
            model=self.llm,
            tools=[calculate],
            system_prompt="你是一个有用的 AI 助手。使用可用的工具来帮助回答用户的问题。",
        )

    def invoke(self, query: str, chat_history: list = None) -> str:
        """
        同步调用 Agent - 使用官方文档风格

        Args:
            query: 用户查询
            chat_history: 聊天历史（可选）

        Returns:
            Agent 的响应
        """
        if not self.agent:
            raise RuntimeError("Agent not initialized")

        messages = []
        if chat_history:
            messages.extend(chat_history)
        messages.append({"role": "user", "content": query})

        result = self.agent.invoke({"messages": messages})

        # 获取最后一条消息的内容
        return result["messages"][-1].content

    def stream(self, query: str, chat_history: list = None):
        """
        流式调用 Agent - 使用官方文档风格
        参考: https://docs.langchain.com/oss/python/langchain/streaming/overview

        Args:
            query: 用户查询
            chat_history: 聊天历史（可选）

        Yields:
            Agent 的响应片段
        """
        if not self.agent:
            raise RuntimeError("Agent not initialized")

        messages = []
        if chat_history:
            messages.extend(chat_history)
        messages.append({"role": "user", "content": query})

        try:
            for token, metadata in self.agent.stream(
                {"messages": messages},
                stream_mode="messages",
            ):
                # token.content_blocks 包含内容块列表
                # 每个块有 type: 'text' 或 'tool_call_chunk' 等
                for block in token.content_blocks:
                    if block.get("type") == "text":
                        # 流式输出文本内容
                        text = block.get("text", "")
                        if text:
                            yield text
        except Exception as e:
            logger.error(f"Stream error: {e}")
            raise

    def stream_direct(self, query: str):
        """
        直接使用 LLM 进行流式调用（绕过 Agent）

        Args:
            query: 用户查询

        Yields:
            Agent 的响应片段
        """
        if not self.llm:
            raise RuntimeError("LLM not initialized")

        for chunk in self.llm.stream(query):
            if hasattr(chunk, "content") and chunk.content:
                yield chunk.content


# 全局 Agent 实例
_agent = None


def get_agent() -> ExampleAgent:
    """获取全局 Agent 实例（单例模式）"""
    global _agent
    if _agent is None:
        _agent = ExampleAgent()
    return _agent
