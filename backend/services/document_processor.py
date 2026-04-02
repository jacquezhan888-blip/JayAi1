"""
文档处理服务
"""
import os
import uuid
import chardet
from pathlib import Path
from typing import List, Dict, Any
from datetime import datetime

from pypdf import PdfReader
from docx import Document as DocxDocument

from config import CHUNK_SIZE, CHUNK_OVERLAP


class DocumentProcessor:
    """文档处理器"""

    def __init__(self):
        self.chunk_size = CHUNK_SIZE
        self.chunk_overlap = CHUNK_OVERLAP

    def detect_file_type(self, filename: str) -> str:
        """检测文件类型"""
        ext = Path(filename).suffix.lower()
        type_map = {
            ".pdf": "pdf",
            ".docx": "docx",
            ".doc": "docx",
            ".txt": "txt"
        }
        return type_map.get(ext, "unknown")

    def read_pdf(self, file_path: str) -> str:
        """读取PDF文件"""
        try:
            reader = PdfReader(file_path)
            text = ""
            for page in reader.pages:
                text += page.extract_text() + "\n"
            return text.strip()
        except Exception as e:
            raise Exception(f"PDF读取失败: {str(e)}")

    def read_docx(self, file_path: str) -> str:
        """读取Word文档"""
        try:
            doc = DocxDocument(file_path)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            return text.strip()
        except Exception as e:
            raise Exception(f"Word文档读取失败: {str(e)}")

    def read_txt(self, file_path: str) -> str:
        """读取TXT文件"""
        try:
            # 先检测编码
            with open(file_path, 'rb') as f:
                raw_data = f.read()
                result = chardet.detect(raw_data)
                encoding = result['encoding'] or 'utf-8'

            # 使用检测到的编码读取
            with open(file_path, 'r', encoding=encoding) as f:
                return f.read()
        except Exception as e:
            # 如果检测失败，尝试常见编码
            for enc in ['utf-8', 'gbk', 'gb2312', 'latin-1']:
                try:
                    with open(file_path, 'r', encoding=enc) as f:
                        return f.read()
                except:
                    continue
            raise Exception(f"TXT文件读取失败: {str(e)}")

    def split_text_into_chunks(self, text: str) -> List[Dict[str, Any]]:
        """将文本分割成chunks"""
        if not text:
            return []

        chunks = []
        start = 0
        text_length = len(text)

        while start < text_length:
            end = start + self.chunk_size

            # 如果不是最后一块，尝试在句号、问号、换行符处分割
            if end < text_length:
                # 寻找最近的分割点
                for delimiter in ['。', '！', '？', '\n\n', '. ', '! ', '? ']:
                    delimiter_pos = text.rfind(delimiter, start, end)
                    if delimiter_pos != -1:
                        end = delimiter_pos + len(delimiter)
                        break

            chunk_text = text[start:end].strip()
            if chunk_text:
                chunks.append({
                    "text": chunk_text,
                    "start": start,
                    "end": end
                })

            start = end - self.chunk_overlap if end < text_length else end

        return chunks

    def process_document(self, file_path: str, document_id: int, title: str) -> Dict[str, Any]:
        """
        处理文档：读取、分块
        返回: {
            "chunks": [{"text": str, "metadata": dict}],
            "total_chunks": int,
            "file_type": str
        }
        """
        # 检测文件类型
        file_type = self.detect_file_type(file_path)

        # 读取文档
        if file_type == "pdf":
            text = self.read_pdf(file_path)
        elif file_type == "docx":
            text = self.read_docx(file_path)
        elif file_type == "txt":
            text = self.read_txt(file_path)
        else:
            raise Exception(f"不支持的文件类型: {file_type}")

        # 分块
        raw_chunks = self.split_text_into_chunks(text)

        # 构建带元数据的chunks
        chunks = []
        for i, chunk in enumerate(raw_chunks):
            chunks.append({
                "text": chunk["text"],
                "metadata": {
                    "document_id": document_id,
                    "title": title,
                    "chunk_index": i,
                    "start_pos": chunk["start"],
                    "end_pos": chunk["end"]
                }
            })

        return {
            "chunks": chunks,
            "total_chunks": len(chunks),
            "file_type": file_type,
            "text_length": len(text)
        }


# 单例
document_processor = DocumentProcessor()
