# src/agents/base.py

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import AsyncGenerator, Optional
import openai


@dataclass
class AgentConfig:
    """Configuration for an agent."""
    name: str
    model_name: str
    api_key: str
    base_url: str
    temperature: float = 0.7
    max_tokens: int = 2000


class BaseAgent(ABC):
    """Base class for all agents."""
    
    def __init__(self, config: AgentConfig):
        self.config = config
        self.client = openai.AsyncOpenAI(
            api_key=config.api_key,
            base_url=config.base_url
        )
    
    @abstractmethod
    async def run(self, message: str, context: dict = None) -> str:
        """Run the agent and return response."""
        pass
    
    @abstractmethod
    async def run_stream(
        self,
        message: str,
        context: dict = None
    ) -> AsyncGenerator[str, None]:
        """Run the agent and stream response."""
        pass
    
    async def _call_llm(
        self,
        messages: list[dict],
        stream: bool = False
    ) -> str | AsyncGenerator[str, None]:
        """Call LLM with messages."""
        try:
            if stream:
                return self._call_llm_stream(messages)
            else:
                response = await self.client.chat.completions.create(
                    model=self.config.model_name,
                    messages=messages,
                    temperature=self.config.temperature,
                    max_tokens=self.config.max_tokens
                )
                return response.choices[0].message.content
        except Exception as e:
            raise Exception(f"LLM call failed: {str(e)}")
    
    async def _call_llm_stream(
        self,
        messages: list[dict]
    ) -> AsyncGenerator[str, None]:
        """Call LLM with streaming."""
        try:
            stream = await self.client.chat.completions.create(
                model=self.config.model_name,
                messages=messages,
                temperature=self.config.temperature,
                max_tokens=self.config.max_tokens,
                stream=True
            )
            
            async for chunk in stream:
                if chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content
        except Exception as e:
            raise Exception(f"LLM stream call failed: {str(e)}")
