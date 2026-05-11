# src/agents/supervisor.py

from typing import AsyncGenerator
from .base import BaseAgent, AgentConfig


class Supervisor:
    """Supervisor agent that routes messages to appropriate agents."""
    
    def __init__(self, config: AgentConfig, agents: dict[str, BaseAgent]):
        self.config = config
        self.agents = agents
    
    async def route(self, message: str, context: dict = None) -> str:
        """
        Route message to appropriate agent.
        
        Returns agent name.
        """
        # TODO: Implement LLM-based routing
        # For now, use simple keyword matching
        
        message_lower = message.lower()
        
        # Check for retrieval keywords
        if any(keyword in message_lower for keyword in [
            "搜索", "查找", "检索", "文档", "search", "find", "look"
        ]):
            return "retrieval"
        
        # Check for analysis keywords
        if any(keyword in message_lower for keyword in [
            "分析", "解释", "为什么", "原因", "analyze", "explain", "why"
        ]):
            return "analysis"
        
        # Check for summary keywords
        if any(keyword in message_lower for keyword in [
            "总结", "概括", "摘要", "summarize", "summary", "概括"
        ]):
            return "summary"
        
        # Default to retrieval
        return "retrieval"
    
    async def run(self, message: str, context: dict = None) -> str:
        """Run supervisor to get routing decision."""
        agent_name = await self.route(message, context)
        return agent_name
    
    async def run_stream(
        self,
        message: str,
        context: dict = None
    ) -> AsyncGenerator[str, None]:
        """Stream supervisor routing decision."""
        agent_name = await self.route(message, context)
        yield agent_name
