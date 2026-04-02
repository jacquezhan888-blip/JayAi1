"""
配置文件
"""
import os
from pathlib import Path

# 项目根目录
BASE_DIR = Path(__file__).resolve().parent.parent

# API配置
API_HOST = "0.0.0.0"
API_PORT = 8000
API_RELOAD = True

# 文件上传配置
UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB
ALLOWED_EXTENSIONS = {".pdf", ".docx", ".doc", ".txt"}

# Milvus配置
MILVUS_HOST = "localhost"
MILVUS_PORT = 19530
COLLECTION_NAME = "knowledge_base"
DIMENSION = 384  # 向量维度，根据embedding模型调整

# PostgreSQL配置（用于存储元数据）
DATABASE_URL = "sqlite:///./knowledge_base.db"  # 小型项目使用SQLite

# LLM配置（选择一个）
LLM_PROVIDER = "anthropic"  # 可选: "anthropic", "openai", "zhipuai"
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
ANTHROPIC_BASE_URL = os.getenv("ANTHROPIC_BASE_URL", "")  # 自定义API端点（如智谱AI）
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
ZHIPUAI_API_KEY = os.getenv("ZHIPUAI_API_KEY", "")

# Embedding配置
EMBEDDING_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"  # 支持中文
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50

# CORS配置
CORS_ORIGINS = [
    "http://localhost:8000",
    "http://localhost:3000",
    "http://127.0.0.1:8000",
]
