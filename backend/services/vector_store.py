"""
向量存储服务 - Milvus
"""
from typing import List, Dict, Any, Optional
from pymilvus import (
    connections, utility, Collection, CollectionSchema,
    FieldSchema, DataType
)
import numpy as np

from config import (
    MILVUS_HOST, MILVUS_PORT, COLLECTION_NAME, DIMENSION
)


class VectorStore:
    """Milvus向量存储"""

    def __init__(self):
        self.collection = None
        self.connected = False
        self.dimension = DIMENSION
        self.collection_name = COLLECTION_NAME

    def connect(self):
        """连接Milvus"""
        try:
            connections.connect(
                alias="default",
                host=MILVUS_HOST,
                port=MILVUS_PORT
            )
            self.connected = True
            print(f"[OK] 已连接到Milvus: {MILVUS_HOST}:{MILVUS_PORT}")
        except Exception as e:
            print(f"[ERROR] Milvus连接失败: {str(e)}")
            self.connected = False
            raise

    def create_collection(self):
        """创建集合"""
        # 检查集合是否存在
        if utility.has_collection(self.collection_name):
            self.collection = Collection(self.collection_name)
            print(f"[OK] 集合 '{self.collection_name}' 已存在")
            return

        # 定义Schema
        fields = [
            FieldSchema(name="id", dtype=DataType.INT64, is_primary=True, auto_id=True),
            FieldSchema(name="document_id", dtype=DataType.INT64),
            FieldSchema(name="chunk_index", dtype=DataType.INT64),
            FieldSchema(name="title", dtype=DataType.VARCHAR, max_length=255),
            FieldSchema(name="text", dtype=DataType.VARCHAR, max_length=65535),
            FieldSchema(name="embedding", dtype=DataType.FLOAT_VECTOR, dim=self.dimension)
        ]

        schema = CollectionSchema(
            fields=fields,
            description="知识库向量集合"
        )

        # 创建集合
        self.collection = Collection(
            name=self.collection_name,
            schema=schema
        )

        # 创建索引
        index_params = {
            "index_type": "HNSW",  # 高性能索引
            "metric_type": "COSINE",  # 余弦相似度
            "params": {
                "M": 16,
                "efConstruction": 256
            }
        }

        self.collection.create_index(
            field_name="embedding",
            index_params=index_params
        )

        print(f"[OK] 集合 '{self.collection_name}' 创建成功")

    def insert_chunks(self, chunks: List[Dict[str, Any]], embeddings: List[List[float]]) -> int:
        """
        插入chunks和向量
        chunks: [{"text": str, "metadata": dict}]
        embeddings: List[List[float]]
        """
        if not chunks or not embeddings:
            return 0

        # 准备数据 - Milvus 需要列式格式
        document_ids = []
        chunk_indices = []
        titles = []
        texts = []
        embedding_vectors = []

        for chunk, embedding in zip(chunks, embeddings):
            metadata = chunk["metadata"]
            document_ids.append(metadata["document_id"])
            chunk_indices.append(metadata["chunk_index"])
            titles.append(metadata["title"])
            texts.append(chunk["text"])
            embedding_vectors.append(embedding)

        # 插入数据（列式格式）
        data = [
            document_ids,
            chunk_indices,
            titles,
            texts,
            embedding_vectors
        ]

        mr = self.collection.insert(data)

        # 刷新以确保数据可搜索
        self.collection.flush()

        return mr.insert_count

    def search(self, query_embedding: List[float], top_k: int = 3) -> List[Dict[str, Any]]:
        """
        向量检索
        query_embedding: 查询向量
        top_k: 返回前K个结果
        """
        # 加载集合到内存
        self.collection.load()

        # 搜索参数
        search_params = {
            "metric_type": "COSINE",
            "params": {"ef": 64}
        }

        # 执行搜索
        results = self.collection.search(
            data=[query_embedding],
            anns_field="embedding",
            param=search_params,
            limit=top_k,
            output_fields=["document_id", "chunk_index", "title", "text"]
        )

        # 格式化结果
        formatted_results = []
        for hit in results[0]:
            formatted_results.append({
                "score": float(hit.score),
                "document_id": int(hit.entity.get("document_id")),
                "chunk_index": int(hit.entity.get("chunk_index")),
                "title": hit.entity.get("title"),
                "text": hit.entity.get("text")
            })

        return formatted_results

    def delete_by_document(self, document_id: int) -> int:
        """删除指定文档的所有向量"""
        expr = f"document_id == {document_id}"
        self.collection.delete(expr)
        return 1

    def get_collection_stats(self) -> Dict[str, Any]:
        """获取集合统计信息"""
        if not self.collection:
            return {"count": 0}

        self.collection.load()
        count = self.collection.num_entities
        return {"count": count}


# 单例
vector_store = VectorStore()
