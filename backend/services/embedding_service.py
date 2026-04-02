"""
Embedding服务 - 文本向量化
"""
from typing import List
from sentence_transformers import SentenceTransformer
import numpy as np

from config import EMBEDDING_MODEL


class EmbeddingService:
    """文本向量化服务"""

    def __init__(self):
        self.model = None
        self.model_name = EMBEDDING_MODEL

    def load_model(self):
        """加载embedding模型"""
        try:
            print(f"正在加载模型: {self.model_name}")
            self.model = SentenceTransformer(self.model_name)
            print(f"[OK] 模型加载成功")
        except Exception as e:
            print(f"[ERROR] 模型加载失败: {str(e)}")
            raise

    def encode_text(self, text: str) -> List[float]:
        """将文本编码为向量"""
        if not self.model:
            self.load_model()

        embedding = self.model.encode(text, convert_to_numpy=True)
        return embedding.tolist()

    def encode_texts(self, texts: List[str]) -> List[List[float]]:
        """批量编码文本"""
        if not self.model:
            self.load_model()

        embeddings = self.model.encode(texts, convert_to_numpy=True)
        return embeddings.tolist()

    def encode_chunks(self, chunks: List[dict]) -> List[List[float]]:
        """
        编码文档chunks
        chunks: [{"text": str, "metadata": dict}]
        返回: List[List[float]]
        """
        texts = [chunk["text"] for chunk in chunks]
        return self.encode_texts(texts)


# 单例
embedding_service = EmbeddingService()
