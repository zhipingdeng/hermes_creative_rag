# src/agents/retrieval_agent.py

from typing import AsyncGenerator
from .base import BaseAgent, AgentConfig


class RetrievalAgent(BaseAgent):
    """Agent for document retrieval and question answering."""
    
    def __init__(self, config: AgentConfig):
        super().__init__(config)
        self.system_prompt = """你是一个文档检索助手。你的任务是：
1. 理解用户的问题
2. 从知识库中检索相关文档
3. 基于检索到的文档生成准确、详细的回答

请确保：
- 回答基于检索到的文档内容
- 如果文档中没有相关信息，明确告知用户
- 引用相关文档来源
- 保持回答的准确性和专业性"""
    
    async def run(self, message: str, context: dict = None) -> str:
        """Run retrieval agent."""
        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": message}
        ]
        
        response = await self._call_llm(messages, stream=False)
        return response
    
    async def run_stream(
        self,
        message: str,
        context: dict = None
    ) -> AsyncGenerator[str, None]:
        """Stream retrieval agent response."""
        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": message}
        ]
        
        async for chunk in await self._call_llm(messages, stream=True):
            yield chunk
