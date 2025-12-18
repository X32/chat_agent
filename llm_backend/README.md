# AssistGen REST API

AssistGen是一个基于深度学习的智能助手API，提供聊天、推理和搜索功能。

## 功能特性

- **聊天功能**：基于DeepSeek或Ollama模型的智能聊天
- **推理功能**：提供深度推理和分析能力
- **搜索功能**：集成搜索服务增强聊天能力
- **用户管理**：支持用户注册、登录和JWT认证
- **数据库连接**：使用SQLAlchemy连接MySQL数据库
- **日志系统**：分级日志记录，便于调试和监控

## API文档

### Swagger UI
访问地址：http://localhost:8000/docs

### ReDoc
访问地址：http://localhost:8000/redoc

## 配置文件

### 配置文件位置
项目配置文件位于：`llm_backend/.env`

### 配置文件示例
配置文件示例位于：`llm_backend/.env.example`

### 主要配置项

#### Deepseek配置
```env
DEEPSEEK_API_KEY=your-deepseek-api-key
DEEPSEEK_BASE_URL=https://api.055ai.cn/v1/
DEEPSEEK_MODEL=deepseek-chat
```

#### Ollama配置
```env
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_CHAT_MODEL=qwen3:1.7b
OLLAMA_REASON_MODEL=deepseek-r1:1.5b
```

#### 服务选择
```env
CHAT_SERVICE=ollama
REASON_SERVICE=ollama
```

#### 数据库配置
```env
DB_HOST=localhost
DB_PORT=3306
DB_NAME=assistgen
DB_USER=root
DB_PASSWORD=password
```

#### JWT配置
```env
JWT_SECRET_KEY=your-secret-key-here-change-in-production
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30
```

## 快速开始

### 1. 安装依赖
```bash
pip install -r requirements.txt
```

### 2. 配置环境变量
```bash
cp .env.example .env
# 编辑.env文件，配置相关参数
```

### 3. 启动服务
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 4. 访问API文档
打开浏览器访问：http://localhost:8000/docs

## 测试

### 运行测试
```bash
PYTHONPATH=. python -m pytest app/test/test_auth.py -v
```

### 测试覆盖
- 用户注册和登录
- JWT认证
- 用户信息获取

## 项目结构

```
llm_backend/
├── app/
│   ├── api/              # API路由
│   │   └── v1/           # API版本1
│   ├── core/             # 核心配置
│   │   ├── config.py     # 配置文件
│   │   ├── database.py   # 数据库连接
│   │   └── logging.py    # 日志配置
│   ├── models/           # 数据模型
│   │   ├── user.py       # 用户模型
│   │   └── chat.py       # 聊天模型
│   ├── services/         # 服务层
│   │   ├── user_service.py   # 用户服务
│   │   ├── llm_factory.py    # LLM工厂
│   │   └── search_service.py # 搜索服务
│   └── test/             # 测试文件
│       └── test_auth.py  # 认证测试
├── docs/                  # 文档目录
├── logs/                  # 日志目录
├── static/                # 静态文件
├── main.py                # 项目入口
├── .env                   # 环境变量
├── .env.example           # 环境变量示例
└── README.md              # 项目说明
```

## 技术栈

- **FastAPI**：现代、快速的Web框架
- **Python 3.9+**：编程语言
- **SQLAlchemy**：ORM框架
- **MySQL**：数据库
- **JWT**：身份认证
- **Pydantic**：数据验证
- **Ollama**：本地LLM模型
- **DeepSeek**：云端LLM模型

## 生产环境部署

### 1. 配置生产环境变量
```env
# 修改.env文件中的配置
JWT_SECRET_KEY=your-production-secret-key
DB_PASSWORD=your-production-db-password
# 其他生产环境配置
```

### 2. 使用Gunicorn部署
```bash
pip install gunicorn
```

### 3. 启动生产服务器
```bash
gunicorn -w 4 -k uvicorn.workers.UvicornWorker main:app --bind 0.0.0.0:8000
```

## 贡献

欢迎提交Issue和Pull Request！

## 许可证

MIT License
