# src/agents/summary_agent.py

from typing import AsyncGenerator
from .base import BaseAgent, AgentConfig


class SummaryAgent(BaseAgent):
    """Agent for summarization."""
    
    def __init__(self, config: AgentConfig):
        super().__init__(config)
        self.system_prompt = """你是一个总结专家。你的任务是：
1. 理解用户提供的内容
2. 提取关键信息和要点
3. 生成简洁、清晰的总结

请确保：
- 保留核心信息
- 去除冗余内容
- 使用清晰的结构
- 突出重点和要点"""
    
    async def run(self, message: str, context: dict = None) -> str:
        """Run summary agent."""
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
        """Stream summary agent response."""
        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": message}
        ]
        
        async for chunk in await self._call_llm(messages, stream=True):
            yield chunk
