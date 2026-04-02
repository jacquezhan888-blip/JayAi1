"""
FastAPI主应用 - Demo模式（不需要Milvus和API密钥）
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from pathlib import Path

from config import CORS_ORIGINS

# 创建FastAPI应用
app = FastAPI(
    title="AI知识库问答系统 - Demo模式",
    description="基于Milvus和FastAPI的企业级智能问答系统",
    version="1.0.0"
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 获取前端目录
frontend_dir = Path(__file__).parent.parent / "frontend"


@app.get("/")
async def root():
    """根路径 - 返回主页"""
    index_file = frontend_dir / "index.html"
    if index_file.exists():
        return HTMLResponse(content=index_file.read_text(encoding="utf-8"))
    return {"message": "请先配置前端文件"}


@app.get("/health")
async def health_check():
    """健康检查"""
    return {
        "status": "ok",
        "mode": "demo",
        "message": "这是Demo模式，仅用于测试前端界面。完整功能需要配置Milvus和API密钥。"
    }


# Demo API端点（模拟数据）
@app.get("/api/documents/")
async def get_documents_demo():
    """获取文档列表（模拟数据）"""
    return [
        {
            "id": 1,
            "title": "示例文档1 - 系统使用指南",
            "description": "这是一个演示文档",
            "file_name": "guide.pdf",
            "file_type": "pdf",
            "file_size": 1024000,
            "status": "ready",
            "chunk_count": 15,
            "created_at": "2026-03-26T12:00:00",
            "updated_at": "2026-03-26T12:00:00"
        },
        {
            "id": 2,
            "title": "示例文档2 - 技术文档",
            "description": "技术说明文档",
            "file_name": "tech.docx",
            "file_type": "docx",
            "file_size": 512000,
            "status": "ready",
            "chunk_count": 8,
            "created_at": "2026-03-26T11:00:00",
            "updated_at": "2026-03-26T11:00:00"
        }
    ]


@app.get("/api/documents/stats/summary")
async def get_stats_demo():
    """获取统计信息（模拟数据）"""
    return {
        "total_documents": 2,
        "ready_documents": 2,
        "total_chunks": 23,
        "vector_count": 23
    }


@app.post("/api/chat/ask")
async def ask_question_demo(request: dict):
    """智能问答（模拟数据）"""
    question = request.get("question", "")
    return {
        "answer": f"""这是Demo模式的演示回答。

您的问题是：{question}

🚀 完整功能启动指南：

1. 配置API密钥
   - 编辑 backend/.env 文件
   - 填写 ANTHROPIC_API_KEY=你的密钥

2. 安装并启动Milvus向量数据库
   - 安装 Docker Desktop
   - 运行: docker-compose up -d

3. 安装完整依赖
   - pip install -r backend/requirements.txt

4. 启动完整服务
   - cd backend
   - python main.py

详细说明请查看 README.md 文件。
""",
        "sources": [
            {
                "title": "Demo模式说明",
                "score": 0.95,
                "preview": "这是一个演示回答，完整功能需要配置Milvus和API密钥..."
            }
        ],
        "total_tokens": 100
    }


if __name__ == "__main__":
    import uvicorn
    import sys
    import io

    # 设置UTF-8编码
    if sys.platform == "win32":
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

    print("\n" + "="*50)
    print("AI知识库问答系统 - Demo模式")
    print("="*50)
    print("\n注意: 这是Demo模式，仅用于测试前端界面")
    print("完整功能需要配置Milvus和API密钥\n")
    print("访问地址: http://localhost:8000")
    print("查看README.md了解完整配置")
    print("="*50 + "\n")

    uvicorn.run(
        "main_demo:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
