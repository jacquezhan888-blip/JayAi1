"""
聊天API路由
"""
from typing import List
from fastapi import APIRouter, HTTPException

from models.schemas import ChatRequest, ChatResponse, ChatMessage
from services.embedding_service import embedding_service
from services.vector_store import vector_store
from services.llm_service import llm_service

router = APIRouter(prefix="/api/chat", tags=["chat"])


@router.post("/ask", response_model=ChatResponse)
async def ask_question(request: ChatRequest):
    """
    智能问答 - 混合模式
    - 如果找到相关文档（相似度>0.3），基于文档回答
    - 如果没有相关文档，使用AI通用知识回答
    """
    try:
        # 1. 将问题向量化
        query_embedding = embedding_service.encode_text(request.question)

        # 2. 检索相关文档
        relevant_chunks = vector_store.search(
            query_embedding=query_embedding,
            top_k=request.top_k
        )

        # 3. 判断文档相关性（相似度阈值0.5）
        has_relevant_docs = False
        if relevant_chunks and relevant_chunks[0].get("score", 0) > 0.5:
            has_relevant_docs = True

        # 4. 准备对话历史
        history = [{"role": msg.role, "content": msg.content} for msg in request.history] if request.history else None

        # 5. 生成回答
        if has_relevant_docs:
            # 模式A: 基于文档回答（RAG模式）
            result = llm_service.generate_answer(
                question=request.question,
                context_chunks=relevant_chunks,
                history=history,
                use_context=True
            )
        else:
            # 模式B: 使用AI通用知识回答（直接问答）
            result = llm_service.generate_answer(
                question=request.question,
                context_chunks=[],
                history=history,
                use_context=False
            )

        return ChatResponse(
            answer=result["answer"],
            sources=result.get("sources", []),
            total_tokens=result.get("tokens", 0)
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"问答失败: {str(e)}")


@router.post("/clear")
async def clear_history():
    """
    清除对话历史（前端维护，这里仅作接口预留）
    """
    return {"success": True, "message": "对话历史已清除"}
