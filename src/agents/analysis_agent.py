# src/agents/analysis_agent.py

from typing import AsyncGenerator
from .base import BaseAgent, AgentConfig


class AnalysisAgent(BaseAgent):
    """Agent for analysis and explanation."""
    
    def __init__(self, config: AgentConfig):
        super().__init__(config)
        self.system_prompt = """你是一个分析专家。你的任务是：
1. 深入分析用户的问题
2. 提供详细的解释和见解
3. 使用清晰的逻辑结构组织回答

请确保：
- 分析问题的各个方面
- 提供背景信息和上下文
- 使用具体例子说明
- 给出有价值的见解和建议"""
    
    async def run(self, message: str, context: dict = None) -> str:
        """Run analysis agent."""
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
        """Stream analysis agent response."""
        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": message}
        ]
        
        async for chunk in await self._call_llm(messages, stream=True):
            yield chunk
