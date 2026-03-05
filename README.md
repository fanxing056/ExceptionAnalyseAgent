# LangChain Agent API

基于 Flask 和 LangChain 的 Agent API 服务，使用官方文档风格。

## 项目结构

```
ExceptionAnalyseAgent/
├── app.py              # Flask 应用入口
├── agent.py            # LangChain Agent 实现
├── requirements.txt    # 依赖管理
├── .env.example       # 环境变量示例
└── README.md          # 项目说明
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

```bash
cp .env.example .env
```

编辑 `.env` 文件，配置 OpenAI API Key 和模型：

```env
OPENAI_API_KEY=sk-your-openai-api-key-here
MODEL_NAME=gpt-4o-mini
MODEL_TEMPERATURE=0.7
```

### 3. 运行服务

```bash
python app.py
```

## API 端点

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | /api/hello | 基础测试 |
| POST | /api/agent | 同步调用 Agent |
| POST | /api/agent/stream | 流式调用 Agent |

## API 使用示例

### 同步调用 Agent

```bash
curl -X POST http://localhost:5000/api/agent \
  -H "Content-Type: application/json" \
  -d '{"query": "你好"}'
```

### 流式调用 Agent

```bash
curl -N -X POST http://localhost:5000/api/agent/stream \
  -H "Content-Type: application/json" \
  -d '{"query": "你好"}'
```

## 依赖项

- Flask 3.0.3
- python-dotenv 1.0.1
- langchain-core 1.2.17
- langchain 1.2.10
- langchain-openai 1.1.10

## 环境变量

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| OPENAI_API_KEY | OpenAI API 密钥 | 必填 |
| OPENAI_BASE_URL | OpenAI API 地址 | https://api.openai.com/v1 |
| MODEL_NAME | 模型名称 | gpt-4o-mini |
| MODEL_TEMPERATURE | 温度参数 (0-2) | 0.7 |
| FLASK_HOST | 服务器地址 | 127.0.0.1 |
| FLASK_PORT | 服务器端口 | 5000 |
| FLASK_DEBUG | 调试模式 | True |

## 官方文档

参考: https://python.langchain.com/docs/
