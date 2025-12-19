# DSAgentChat

一个基于 Deepseek V3 & R1 构建的 Agent 对话式应用服务


## 环境要求

- Python 3.11+
- Ollama (可选，如果需要使用本地模型)

## 安装步骤

1. 创建并激活虚拟环境
```bash
python -m venv .venv

# 如果是Windows操作系统

# 更改执行策略：
Set-ExecutionPolicy RemoteSigned

# 激活虚拟环境
.venv\Scripts\activate

# 如果是 Linux/Mac 操作系统
source .venv/bin/activate
```

2. 安装依赖
```bash
pip install -r requirements.txt
```

4. 创建配置文件
```bash
# 复制示例配置文件，注意， .env 文件需要放在 llm_backend 目录下
cp .env.example .env
```

## 配置说明

创建 `.env` 文件并配置以下内容：

```env
# Deepseek settings
DEEPSEEK_API_KEY=your-api-key
DEEPSEEK_BASE_URL=https://api.deepseek.com/v1

# Ollama settings
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_CHAT_MODEL=qwen2.5:1.5b
OLLAMA_REASON_MODEL=deepseek-r1:32b

# Service selection (deepseek or ollama)
CHAT_SERVICE=deepseek
REASON_SERVICE=ollama

# SerpAPI 配置 (搜索增强) , 本期代码没有使用，可以忽略，会在第四期项目中介绍联网检索功能，但需要写上该配置
SERPAPI_KEY=your-serpapi-key
```

配置说明：
- `DEEPSEEK_API_KEY`: Deepseek API 密钥
- `DEEPSEEK_BASE_URL`: Deepseek API 地址
- `OLLAMA_BASE_URL`: Ollama 服务地址
- `OLLAMA_CHAT_MODEL`: Ollama 聊天模型名称
- `OLLAMA_REASON_MODEL`: Ollama 推理模型名称
- `CHAT_SERVICE`: 聊天服务类型 (deepseek 或 ollama)
- `REASON_SERVICE`: 推理服务类型 (deepseek 或 ollama)

## 启动服务

```bash
cd llm_backend
# 开发模式
uvicorn main:app --reload --port 8000

# 生产模式
uvicorn main:app --host 0.0.0.0 --port 8000

uvicorn main:app --reload --host 0.0.0.0 --port 8000 --env-file .env
```

服务启动后访问：
- 前端页面：http://localhost:8000/
- API 文档：http://localhost:8000/docs
- 健康检查：http://localhost:8000/health


## 前端项目

本项目配套的前端实现请参考：[My-DeepSeek-Web](https://github.com/MuYuCheney/My-DeepSeek-Web)

前端项目提供了完整的用户界面，支持：
- 智能对话
- Markdown 渲染
- 代码高亮
- 流式输出
- 聊天记录

## HTTP API接口文档

### 认证相关接口

#### 用户注册
**路径**: `/api/v1/auth/register`
**方法**: `POST`
**参数**:
- `email`: 用户邮箱
- `password`: 用户密码
**响应**:
```json
{
  "message": "User registered successfully",
  "user_id": 1,
  "email": "user@example.com"
}
```

#### 用户登录
**路径**: `/api/v1/auth/token`
**方法**: `POST`
**参数**:
- `username`: 用户邮箱（OAuth2密码流程使用username字段）
- `password`: 用户密码
**响应**:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

#### 获取当前用户信息
**路径**: `/api/v1/auth/me`
**方法**: `GET`
**认证**: 需要在请求头中添加 `Authorization: Bearer <access_token>`
**响应**:
```json
{
  "user_id": 1,
  "email": "user@example.com",
  "is_active": true,
  "is_superuser": false,
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

### 核心功能接口

#### 聊天接口
**路径**: `/chat`
**方法**: `POST`
**请求体**:
```json
{
  "messages": [
    {
      "role": "user",
      "content": "你好，请介绍一下你自己"
    }
  ]
}
```
**响应**: 流式响应，使用 Server-Sent Events (SSE) 格式返回聊天内容

#### 推理接口
**路径**: `/reason`
**方法**: `POST`
**请求体**:
```json
{
  "messages": [
    {
      "role": "user",
      "content": "请分析一下这个问题..."
    }
  ]
}
```
**响应**: 流式响应，使用 Server-Sent Events (SSE) 格式返回推理结果

#### 带搜索功能的聊天接口
**路径**: `/search`
**方法**: `POST`
**请求体**:
```json
{
  "messages": [
    {
      "role": "user",
      "content": "请搜索最新的技术资讯"
    }
  ]
}
```
**响应**: 流式响应，使用 Server-Sent Events (SSE) 格式返回搜索增强的聊天内容

#### 健康检查
**路径**: `/health`
**方法**: `GET`
**响应**:
```json
{
  "status": "ok"
}
```

## 注意事项

1. `.env` 文件包含敏感信息，已添加到 `.gitignore`，不会上传到代码仓库
2. `.venv` 虚拟环境目录也已添加到 `.gitignore`
3. 使用 Ollama 时需要确保 Ollama 服务已启动且可访问
4. 建议在生产环境中配置 CORS 和安全设置

## License

MIT 