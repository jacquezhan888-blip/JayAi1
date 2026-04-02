# AI知识库问答系统

基于 FastAPI + Milvus + 原生 HTML/JS 的企业级智能问答系统

## 功能特性

- 📚 **文档管理**：支持上传 PDF、Word、TXT 文档
- 🤖 **智能问答**：基于文档内容的智能问答
- 🔍 **语义检索**：使用向量检索技术
- 💬 **多轮对话**：支持上下文对话
- 📊 **状态追踪**：实时显示文档处理状态

## 技术栈

### 后端
- **FastAPI** - 高性能 Python Web 框架
- **Milvus** - 开源向量数据库
- **SQLAlchemy** - ORM
- **LangChain** - LLM 应用框架
- **Sentence Transformers** - 文本向量化

### 前端
- **原生 HTML + JavaScript** - 无框架依赖
- **响应式设计** - 支持移动端

### AI/ML
- **Claude API / OpenAI API / 智谱AI** - 大语言模型
- **Sentence Transformers** - 中文支持的 Embedding 模型

## 快速开始

### 1. 环境要求

- Python 3.8+
- Milvus 2.3+
- SQLite (默认) 或 PostgreSQL

### 2. 安装 Milvus

#### 使用 Docker（推荐）

```bash
docker run -d \
  --name milvus-standalone \
  -p 19530:19530 \
  -p 9091:9091 \
  -v /path/to/milvus:/var/lib/milvus \
  milvusdb/milvus:latest
```

#### 使用 Docker Compose

```bash
cd docker
docker-compose up -d
```

### 3. 配置环境变量

#### 方式一：使用配置脚本（推荐）

```bash
python setup_zhipuai.py
```

按照提示输入你的API密钥即可。

#### 方式二：手动配置

创建 `backend/.env` 文件：

```bash
# 智谱AI（推荐，国内访问快）
ZHIPUAI_API_KEY=your_zhipuai_api_key_here

# 或使用其他API
# ANTHROPIC_API_KEY=your_anthropic_api_key_here
# OPENAI_API_KEY=your_openai_api_key_here

# 数据库（可选，默认使用 SQLite）
# DATABASE_URL=postgresql://user:password@localhost/knowledge_base
```

**获取智谱AI密钥**：https://open.bigmodel.cn/usercenter/apikeys

### 4. 安装依赖

```bash
cd backend
pip install -r requirements.txt
```

### 5. 启动服务

```bash
cd backend
python main.py
```

服务将在 http://localhost:8000 启动

### 6. 访问前端

打开浏览器访问：
- 主页: http://localhost:8000/index.html
- 上传: http://localhost:8000/upload.html
- 问答: http://localhost:8000/chat.html

## 项目结构

```
.
├── backend/
│   ├── main.py                 # FastAPI 主应用
│   ├── config.py               # 配置文件
│   ├── requirements.txt        # Python 依赖
│   ├── models/                 # 数据模型
│   │   ├── schemas.py          # API Schema
│   │   └── database.py         # 数据库模型
│   ├── services/               # 业务逻辑
│   │   ├── document_processor.py  # 文档处理
│   │   ├── embedding_service.py   # 向量化服务
│   │   ├── vector_store.py        # Milvus 操作
│   │   └── llm_service.py         # LLM 调用
│   └── routers/                # API 路由
│       ├── documents.py        # 文档管理
│       └── chat.py             # 问答接口
├── frontend/
│   ├── index.html              # 主页
│   ├── upload.html             # 上传页面
│   ├── chat.html               # 问答页面
│   ├── css/
│   │   └── style.css           # 样式
│   └── js/
│       └── app.js              # 前端逻辑
└── README.md
```

## API 文档

启动服务后访问：
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### 主要 API

#### 文档管理
- `POST /api/documents/upload` - 上传文档
- `GET /api/documents/` - 获取文档列表
- `GET /api/documents/{id}` - 获取文档详情
- `DELETE /api/documents/{id}` - 删除文档
- `GET /api/documents/stats/summary` - 获取统计信息

#### 问答
- `POST /api/chat/ask` - 智能问答
- `POST /api/chat/clear` - 清空对话历史

## 配置说明

### 修改配置

编辑 `backend/config.py`：

```python
# Milvus 配置
MILVUS_HOST = "localhost"
MILVUS_PORT = 19530

# LLM 选择
LLM_PROVIDER = "anthropic"  # 或 "openai"

# Embedding 模型
EMBEDDING_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

# 文档分块
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50
```

### 更换 Embedding 模型

支持任何 Sentence Transformers 模型，推荐：

- 中文优化: `shibing624/text2vec-base-chinese`
- 多语言: `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`
- 英文: `sentence-transformers/all-MiniLM-L6-v2`

## 常见问题

### 1. Milvus 连接失败

检查 Milvus 是否正常运行：
```bash
docker ps | grep milvus
```

### 2. 模型下载慢

使用国内镜像：
```bash
export HF_ENDPOINT=https://hf-mirror.com
```

### 3. 文件上传失败

检查：
- 文件大小是否超过 50MB
- 文件格式是否支持
- 上传目录权限

## 部署

### Docker 部署

```bash
# 构建镜像
docker build -t ai-knowledge-base .

# 运行容器
docker run -d -p 8000:8000 \
  -v $(pwd)/uploads:/app/uploads \
  -e ANTHROPIC_API_KEY=your_key \
  ai-knowledge-base
```

### 生产环境建议

1. 使用 Gunicorn + Uvicorn 部署
2. 配置 Nginx 反向代理
3. 使用 PostgreSQL 替代 SQLite
4. 配置 Milvus 集群模式
5. 启用 HTTPS

## 开发

### 运行开发服务器

```bash
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 运行测试

```bash
pytest
```

## 许可证

MIT License

## 支持

如有问题，请提交 Issue
