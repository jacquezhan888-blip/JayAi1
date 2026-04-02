"""
FastAPI主应用
"""
from dotenv import load_dotenv
load_dotenv()  # 加载环境变量

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from config import CORS_ORIGINS
from models.database import init_db
from routers import documents, chat
from services.embedding_service import embedding_service
from services.vector_store import vector_store

# 创建FastAPI应用
app = FastAPI(
    title="AI知识库问答系统",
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

# 注册路由
app.include_router(documents.router)
app.include_router(chat.router)


@app.on_event("startup")
async def startup_event():
    """应用启动事件"""
    print("\n" + "="*50)
    print("[启动] AI知识库问答系统启动中...")
    print("="*50 + "\n")

    # 1. 初始化数据库
    print("1. 初始化数据库...")
    init_db()

    # 2. 连接Milvus
    print("2. 连接Milvus向量数据库...")
    try:
        vector_store.connect()
        vector_store.create_collection()
    except Exception as e:
        print(f"[警告] Milvus连接失败，某些功能可能不可用: {str(e)}")

    # 3. 加载Embedding模型
    print("3. 加载Embedding模型...")
    try:
        embedding_service.load_model()
    except Exception as e:
        print(f"[警告] 模型加载失败: {str(e)}")

    print("\n[完成] 系统启动完成！")
    print("="*50 + "\n")


@app.get("/api/health")
async def health_check():
    """健康检查接口"""
    vector_stats = vector_store.get_collection_stats() if vector_store.connected else {"count": 0}
    return {
        "status": "ok",
        "milvus_connected": vector_store.connected,
        "document_count": vector_stats["count"]
    }


# 挂载静态文件
import os
frontend_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend")
app.mount("/", StaticFiles(directory=frontend_path, html=True), name="frontend")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
