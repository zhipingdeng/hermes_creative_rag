# src/api/v1/chat/service.py

import json
import uuid
from typing import AsyncGenerator, Optional
from datetime import datetime
import redis.asyncio as redis

from src.config.settings import get_settings
from src.agents.supervisor import Supervisor
from src.agents.retrieval_agent import RetrievalAgent
from src.agents.analysis_agent import AnalysisAgent
from src.agents.summary_agent import SummaryAgent
from src.agents.base import AgentConfig


class ChatService:
    def __init__(self):
        self.settings = get_settings()
        self.supervisor = self._init_supervisor()
        self.redis_client = redis.Redis(
            host='localhost',
            port=6379,
            db=0,
            decode_responses=True
        )
    
    def _init_supervisor(self) -> Supervisor:
        """Initialize supervisor with all agents."""
        # Create agent configs
        supervisor_config = AgentConfig(
            name="supervisor",
            model_name=self.settings.llm_model_name,
            api_key=self.settings.llm_api_key,
            base_url=self.settings.llm_base_url
        )
        
        retrieval_config = AgentConfig(
            name="retrieval",
            model_name=self.settings.llm_model_name,
            api_key=self.settings.llm_api_key,
            base_url=self.settings.llm_base_url
        )
        
        analysis_config = AgentConfig(
            name="analysis",
            model_name=self.settings.llm_model_name,
            api_key=self.settings.llm_api_key,
            base_url=self.settings.llm_base_url
        )
        
        summary_config = AgentConfig(
            name="summary",
            model_name=self.settings.llm_model_name,
            api_key=self.settings.llm_api_key,
            base_url=self.settings.llm_base_url
        )
        
        # Create agents
        retrieval_agent = RetrievalAgent(config=retrieval_config)
        analysis_agent = AnalysisAgent(config=analysis_config)
        summary_agent = SummaryAgent(config=summary_config)
        
        # Create supervisor
        supervisor = Supervisor(
            config=supervisor_config,
            agents={
                "retrieval": retrieval_agent,
                "analysis": analysis_agent,
                "summary": summary_agent
            }
        )
        
        return supervisor
    
    def _get_history_key(self, user_id: str, conversation_id: str) -> str:
        """Get Redis key for conversation history."""
        return f"chat:history:{user_id}:{conversation_id}"
    
    async def _load_history(self, user_id: str, conversation_id: str) -> list[dict]:
        """Load conversation history from Redis."""
        try:
            key = self._get_history_key(user_id, conversation_id)
            history_json = await self.redis_client.get(key)
            
            if history_json:
                return json.loads(history_json)
            return []
        except Exception as e:
            print(f"Error loading history: {e}")
            return []
    
    async def _save_message(self, user_id: str, conversation_id: str, message: dict):
        """Save message to Redis."""
        try:
            # Load existing history
            history = await self._load_history(user_id, conversation_id)
            
            # Add new message
            history.append(message)
            
            # Keep only last 50 messages
            if len(history) > 50:
                history = history[-50:]
            
            # Save to Redis
            key = self._get_history_key(user_id, conversation_id)
            await self.redis_client.set(
                key,
                json.dumps(history),
                ex=86400 * 7  # Expire after 7 days
            )
        except Exception as e:
            print(f"Error saving message: {e}")
    
    async def _supervisor_route(self, message: str, history: list[dict]) -> str:
        """
        Use supervisor to route message to appropriate agent.
        
        Returns agent name: 'retrieval', 'analysis', or 'summary'
        """
        # Build context for supervisor
        context = {
            "message": message,
            "history": history[-5:] if history else []  # Last 5 messages for context
        }
        
        # Supervisor decides which agent to use
        # This is a simplified version - in production, use LLM for classification
        message_lower = message.lower()
        
        # Simple keyword-based routing (replace with LLM classification)
        if any(keyword in message_lower for keyword in ["搜索", "查找", "检索", "文档", "search", "find"]):
            return "retrieval"
        elif any(keyword in message_lower for keyword in ["分析", "解释", "为什么", "analyze", "explain", "why"]):
            return "analysis"
        elif any(keyword in message_lower for keyword in ["总结", "概括", "摘要", "summarize", "summary"]):
            return "summary"
        else:
            # Default to retrieval for general questions
            return "retrieval"
    
    async def chat_stream(
        self,
        user_id: str,
        message: str,
        conversation_id: Optional[str] = None
    ) -> AsyncGenerator[dict, None]:
        """
        Main chat streaming function.
        
        Flow:
        1. Load history from Redis
        2. Supervisor routes to appropriate agent
        3. Agent generates streaming response
        4. Messages stored in Redis
        """
        # Generate conversation ID if not provided
        if not conversation_id:
            conversation_id = str(uuid.uuid4())
        
        # Load history
        history = await self._load_history(user_id, conversation_id)
        
        # Save user message
        user_message = {
            "role": "user",
            "content": message,
            "timestamp": datetime.utcnow().isoformat()
        }
        await self._save_message(user_id, conversation_id, user_message)
        
        # Supervisor routing
        agent_name = await self._supervisor_route(message, history)
        
        # Get the selected agent
        agent = self.supervisor.agents.get(agent_name)
        if not agent:
            yield {
                "content": f"Error: Agent '{agent_name}' not found",
                "agent": "system",
                "done": True
            }
            return
        
        # Generate response based on agent type
        full_response = ""
        
        if agent_name == "retrieval":
            # Retrieval agent: search documents first, then generate response
            async for chunk in self._retrieval_agent_stream(agent, message, history):
                full_response += chunk["content"]
                yield chunk
        
        elif agent_name == "analysis":
            # Analysis agent: analyze and explain
            async for chunk in self._analysis_agent_stream(agent, message, history):
                full_response += chunk["content"]
                yield chunk
        
        elif agent_name == "summary":
            # Summary agent: summarize content
            async for chunk in self._summary_agent_stream(agent, message, history):
                full_response += chunk["content"]
                yield chunk
        
        # Save assistant message
        assistant_message = {
            "role": "assistant",
            "content": full_response,
            "agent": agent_name,
            "timestamp": datetime.utcnow().isoformat()
        }
        await self._save_message(user_id, conversation_id, assistant_message)
    
    async def _retrieval_agent_stream(
        self,
        agent: RetrievalAgent,
        message: str,
        history: list[dict]
    ) -> AsyncGenerator[dict, None]:
        """Stream response from retrieval agent."""
        # TODO: Implement actual retrieval agent streaming
        # For now, simulate streaming
        
        # Simulate document search
        yield {
            "content": "正在搜索相关文档...\n\n",
            "agent": "retrieval",
            "done": False
        }
        
        # Simulate response generation
        response = f"根据搜索结果，关于「{message}」的回答：\n\n"
        response += "这是一个示例回答。在实际实现中，这里会包含从文档中检索到的相关信息。"
        
        for char in response:
            yield {
                "content": char,
                "agent": "retrieval",
                "done": False
            }
        
        yield {
            "content": "",
            "agent": "retrieval",
            "done": True
        }
    
    async def _analysis_agent_stream(
        self,
        agent: AnalysisAgent,
        message: str,
        history: list[dict]
    ) -> AsyncGenerator[dict, None]:
        """Stream response from analysis agent."""
        # TODO: Implement actual analysis agent streaming
        # For now, simulate streaming
        
        response = f"对「{message}」的分析：\n\n"
        response += "这是一个分析回答的示例。在实际实现中，这里会包含详细的分析和解释。"
        
        for char in response:
            yield {
                "content": char,
                "agent": "analysis",
                "done": False
            }
        
        yield {
            "content": "",
            "agent": "analysis",
            "done": True
        }
    
    async def _summary_agent_stream(
        self,
        agent: SummaryAgent,
        message: str,
        history: list[dict]
    ) -> AsyncGenerator[dict, None]:
        """Stream response from summary agent."""
        # TODO: Implement actual summary agent streaming
        # For now, simulate streaming
        
        response = f"关于「{message}」的总结：\n\n"
        response += "这是一个总结回答的示例。在实际实现中，这里会包含对相关内容的概括和摘要。"
        
        for char in response:
            yield {
                "content": char,
                "agent": "summary",
                "done": False
            }
        
        yield {
            "content": "",
            "agent": "summary",
            "done": True
        }
    
    async def get_history(self, user_id: str, conversation_id: str) -> list[dict]:
        """Get conversation history."""
        return await self._load_history(user_id, conversation_id)
    
    async def clear_history(self, user_id: str, conversation_id: str):
        """Clear conversation history."""
        try:
            key = self._get_history_key(user_id, conversation_id)
            await self.redis_client.delete(key)
        except Exception as e:
            print(f"Error clearing history: {e}")
