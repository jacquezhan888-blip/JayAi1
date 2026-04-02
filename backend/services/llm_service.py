"""
LLM服务 - 支持Claude、OpenAI和智谱AI
"""
import os
from typing import List, Dict, Any, Optional

from anthropic import Anthropic
from openai import OpenAI

from config import LLM_PROVIDER, ANTHROPIC_API_KEY, ANTHROPIC_BASE_URL, OPENAI_API_KEY, ZHIPUAI_API_KEY

# 智谱AI客户端（延迟导入，避免没有密钥时报错）
ZhipuAIClient = None

if LLM_PROVIDER == "zhipuai" or ZHIPUAI_API_KEY:
    try:
        from zhipuai import ZhipuAI
        ZhipuAIClient = ZhipuAI
    except ImportError:
        print("[警告] 未安装zhipuai包，运行: pip install zhipuai")


class LLMService:
    """LLM调用服务"""

    def __init__(self):
        self.provider = LLM_PROVIDER
        self.anthropic_client = None
        self.openai_client = None
        self.zhipuai_client = None

        # 初始化客户端
        if self.provider == "anthropic" and ANTHROPIC_API_KEY:
            # 如果有自定义base_url（如智谱AI），使用它
            if ANTHROPIC_BASE_URL:
                self.anthropic_client = Anthropic(
                    api_key=ANTHROPIC_API_KEY,
                    base_url=ANTHROPIC_BASE_URL
                )
            else:
                self.anthropic_client = Anthropic(api_key=ANTHROPIC_API_KEY)
        elif self.provider == "openai" and OPENAI_API_KEY:
            self.openai_client = OpenAI(api_key=OPENAI_API_KEY)
        elif self.provider == "zhipuai" and ZHIPUAI_API_KEY and ZhipuAIClient:
            self.zhipuai_client = ZhipuAIClient(api_key=ZHIPUAI_API_KEY)

    def generate_answer(
        self,
        question: str,
        context_chunks: List[Dict[str, Any]],
        history: Optional[List[Dict[str, str]]] = None,
        use_context: bool = True
    ) -> Dict[str, Any]:
        """
        生成回答
        question: 用户问题
        context_chunks: 检索到的相关文档片段
        history: 对话历史
        use_context: 是否使用文档上下文（True=基于文档回答，False=通用知识回答）
        返回: {"answer": str, "sources": list, "tokens": int}
        """
        # 构建提示词
        if use_context and context_chunks:
            # 基于文档回答（RAG模式）
            context = self._build_context(context_chunks)
            prompt = self._build_rag_prompt(question, context, history)
        else:
            # 使用通用知识回答（直接问答模式）
            prompt = self._build_direct_prompt(question, history)

        # 调用LLM
        if self.provider == "anthropic":
            return self._call_claude(prompt, context_chunks if use_context else [])
        elif self.provider == "openai":
            return self._call_openai(prompt, context_chunks if use_context else [])
        elif self.provider == "zhipuai":
            return self._call_zhipuai(prompt, context_chunks if use_context else [])
        else:
            raise Exception(f"不支持的LLM提供商: {self.provider}")

    def _build_context(self, chunks: List[Dict[str, Any]]) -> str:
        """构建上下文文本"""
        if not chunks:
            return "（没有找到相关文档）"

        context_parts = []
        for i, chunk in enumerate(chunks, 1):
            context_parts.append(
                f"[文档{i}] {chunk['title']}\n{chunk['text']}"
            )
        return "\n\n".join(context_parts)

    def _build_rag_prompt(
        self,
        question: str,
        context: str,
        history: Optional[List[Dict[str, str]]] = None
    ) -> str:
        """构建RAG模式提示词（基于文档回答）"""
        prompt = f"""你是一个专业的AI助手，基于以下知识库内容回答用户问题。

知识库内容：
{context}

用户问题：{question}

请根据知识库内容回答问题。如果知识库中没有相关信息，请明确说明。
回答要求：
1. 准确、清晰、简洁
2. 使用中文回答
3. 必要时引用知识库中的具体内容
4. 不要编造知识库之外的信息
"""

        # 如果有对话历史，添加到提示词
        if history:
            history_text = "\n\n对话历史：\n"
            for msg in history[-3:]:  # 只使用最近3条历史
                role = "用户" if msg["role"] == "user" else "助手"
                history_text += f"{role}: {msg['content']}\n"
            prompt = history_text + "\n" + prompt

        return prompt

    def _build_direct_prompt(
        self,
        question: str,
        history: Optional[List[Dict[str, str]]] = None
    ) -> str:
        """构建直接问答提示词（使用AI通用知识）"""
        prompt = f"""你是一个专业的AI助手，请直接回答用户的问题。

用户问题：{question}

请用你的知识库和能力来回答这个问题。
回答要求：
1. 准确、清晰、有条理
2. 使用中文回答
3. 如果问题涉及具体数据或最新信息，请说明信息的时效性
4. 可以适当举例说明
"""

        # 如果有对话历史，添加到提示词
        if history:
            history_text = "\n\n对话历史：\n"
            for msg in history[-3:]:
                role = "用户" if msg["role"] == "user" else "助手"
                history_text += f"{role}: {msg['content']}\n"
            prompt = history_text + "\n" + prompt

        return prompt

    def _call_claude(
        self,
        prompt: str,
        context_chunks: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """调用Claude API"""
        try:
            response = self.anthropic_client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=2048,
                messages=[{
                    "role": "user",
                    "content": prompt
                }]
            )

            answer = response.content[0].text
            tokens = response.usage.input_tokens + response.usage.output_tokens

            # 提取来源信息
            sources = self._extract_sources(context_chunks)

            return {
                "answer": answer,
                "sources": sources,
                "tokens": tokens
            }
        except Exception as e:
            raise Exception(f"Claude API调用失败: {str(e)}")

    def _call_openai(
        self,
        prompt: str,
        context_chunks: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """调用OpenAI API"""
        try:
            response = self.openai_client.chat.completions.create(
                model="gpt-4",
                messages=[{
                    "role": "user",
                    "content": prompt
                }],
                max_tokens=2048
            )

            answer = response.choices[0].message.content
            tokens = response.usage.total_tokens

            # 提取来源信息
            sources = self._extract_sources(context_chunks)

            return {
                "answer": answer,
                "sources": sources,
                "tokens": tokens
            }
        except Exception as e:
            raise Exception(f"OpenAI API调用失败: {str(e)}")

    def _call_zhipuai(
        self,
        prompt: str,
        context_chunks: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """调用智谱AI API"""
        try:
            response = self.zhipuai_client.chat.completions.create(
                model="glm-4-flash",  # 使用智谱AI的模型
                messages=[{
                    "role": "user",
                    "content": prompt
                }],
                max_tokens=2048,
                temperature=0.7
            )

            answer = response.choices[0].message.content
            tokens = response.usage.total_tokens if hasattr(response, 'usage') else 0

            # 提取来源信息
            sources = self._extract_sources(context_chunks)

            return {
                "answer": answer,
                "sources": sources,
                "tokens": tokens
            }
        except Exception as e:
            raise Exception(f"智谱AI API调用失败: {str(e)}")

    def _extract_sources(self, chunks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """提取来源信息"""
        sources = []
        seen_titles = set()

        for chunk in chunks:
            title = chunk.get("title", "未知文档")
            if title not in seen_titles:
                sources.append({
                    "title": title,
                    "score": chunk.get("score", 0.0),
                    "preview": chunk.get("text", "")[:100] + "..."
                })
                seen_titles.add(title)

        return sources


# 单例
llm_service = LLMService()
