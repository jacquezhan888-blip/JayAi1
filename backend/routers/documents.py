"""
文档管理API路由
"""
import os
import shutil
from pathlib import Path
from typing import List
from datetime import datetime

from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from models.database import get_db, Document
from models.schemas import DocumentUpload, DocumentResponse, DocumentStatus
from services.document_processor import document_processor
from services.embedding_service import embedding_service
from services.vector_store import vector_store

from config import UPLOAD_DIR, ALLOWED_EXTENSIONS, MAX_FILE_SIZE

router = APIRouter(prefix="/api/documents", tags=["documents"])


@router.post("/upload", response_model=dict)
async def upload_document(
    title: str = Query(..., description="文档标题"),
    file: UploadFile = File(...),
    description: str = Query(None, description="文档描述"),
    db: Session = Depends(get_db)
):
    """
    上传文档
    """
    # 验证文件类型
    file_ext = Path(file.filename).suffix.lower()
    if file_ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"不支持的文件类型。支持的类型: {', '.join(ALLOWED_EXTENSIONS)}"
        )

    # 创建文档记录
    document = Document(
        title=title,
        description=description,
        file_name=file.filename,
        file_type=file_ext[1:],  # 去掉点号
        file_path="",  # 稍后更新
        file_size=0,  # 稍后更新
        status=DocumentStatus.UPLOADING
    )
    db.add(document)
    db.commit()
    db.refresh(document)

    # 保存文件
    document_dir = UPLOAD_DIR / str(document.id)
    document_dir.mkdir(exist_ok=True)
    file_path = document_dir / file.filename

    try:
        # 读取文件内容
        content = await file.read()

        # 检查文件大小
        if len(content) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=400,
                detail=f"文件过大。最大允许 {MAX_FILE_SIZE // (1024*1024)}MB"
            )

        # 保存到磁盘
        with open(file_path, "wb") as f:
            f.write(content)

        # 更新文档记录
        document.file_path = str(file_path)
        document.file_size = len(content)
        document.status = DocumentStatus.PROCESSING
        db.commit()

        # 处理文档（分块、向量化）
        process_document_async(document.id, file_path, title, db)

        return {
            "success": True,
            "document_id": document.id,
            "message": "文档上传成功，正在处理中..."
        }

    except Exception as e:
        # 发生错误，清理文件和记录
        if file_path.exists():
            os.remove(file_path)
        document.status = DocumentStatus.ERROR
        document.error_message = str(e)
        db.commit()
        raise HTTPException(status_code=500, detail=f"文档处理失败: {str(e)}")


def process_document_async(document_id: int, file_path: str, title: str, db: Session):
    """
    异步处理文档（分块、向量化）
    """
    try:
        # 1. 处理文档（读取、分块）
        result = document_processor.process_document(file_path, document_id, title)
        chunks = result["chunks"]

        # 2. 生成向量
        embeddings = embedding_service.encode_chunks(chunks)

        # 3. 存储到Milvus
        vector_store.insert_chunks(chunks, embeddings)

        # 4. 更新数据库状态
        document = db.query(Document).filter(Document.id == document_id).first()
        if document:
            document.status = DocumentStatus.READY
            document.chunk_count = result["total_chunks"]
            db.commit()

        print(f"[OK] 文档处理完成: {title} ({len(chunks)} 个chunks)")

    except Exception as e:
        # 更新错误状态
        document = db.query(Document).filter(Document.id == document_id).first()
        if document:
            document.status = DocumentStatus.ERROR
            document.error_message = str(e)
            db.commit()
        print(f"[ERROR] 文档处理失败: {str(e)}")


@router.get("/", response_model=List[DocumentResponse])
def get_documents(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """
    获取文档列表
    """
    documents = db.query(Document).order_by(Document.created_at.desc()).offset(skip).limit(limit).all()
    return documents


@router.get("/{document_id}", response_model=DocumentResponse)
def get_document(document_id: int, db: Session = Depends(get_db)):
    """
    获取单个文档详情
    """
    document = db.query(Document).filter(Document.id == document_id).first()
    if not document:
        raise HTTPException(status_code=404, detail="文档不存在")
    return document


@router.delete("/{document_id}")
def delete_document(document_id: int, db: Session = Depends(get_db)):
    """
    删除文档
    """
    document = db.query(Document).filter(Document.id == document_id).first()
    if not document:
        raise HTTPException(status_code=404, detail="文档不存在")

    try:
        # 1. 删除向量数据
        vector_store.delete_by_document(document_id)

        # 2. 删除文件
        file_path = Path(document.file_path)
        if file_path.exists():
            shutil.rmtree(file_path.parent)

        # 3. 删除数据库记录
        db.delete(document)
        db.commit()

        return {"success": True, "message": "文档删除成功"}

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"删除失败: {str(e)}")


@router.get("/stats/summary")
def get_stats(db: Session = Depends(get_db)):
    """
    获取统计信息
    """
    total_docs = db.query(Document).count()
    ready_docs = db.query(Document).filter(Document.status == DocumentStatus.READY).count()
    total_chunks = db.query(Document).with_entities(Document.chunk_count).all()
    total_chunks = sum([c[0] or 0 for c in total_chunks])

    vector_stats = vector_store.get_collection_stats()

    return {
        "total_documents": total_docs,
        "ready_documents": ready_docs,
        "total_chunks": total_chunks,
        "vector_count": vector_stats["count"]
    }
