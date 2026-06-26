"""
Base Agent Class for AWS Bedrock Nova Pro Integration
"""

import os
import json
import time
import re
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List, Union
from dataclasses import dataclass, field

import boto3
from langchain_aws import ChatBedrockConverse
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import JsonOutputParser
from langchain_core.tools import BaseTool

from config import get_settings, AGENT_METADATA

settings = get_settings()


@dataclass
class AgentResponse:
    """Standard response structure for all agents"""
    content: str
    agent_name: str
    agent_role: str
    agent_color: str
    agent_avatar: str
    metadata: Dict[str, Any] = field(default_factory=dict)
    tools_used: List[str] = field(default_factory=list)
    duration_ms: int = 0
    

class BaseBedrockAgent(ABC):
    """
    Base class for all agents using AWS Bedrock Nova Pro.
    Provides common functionality for LLM interaction, tool binding, and response formatting.
    """
    
    @staticmethod
    def _normalize_content(content: Any) -> str:
        """
        Normalize content from AWS Bedrock responses.
        AWS Bedrock may return content as a list of content blocks.
        Also strips <thinking> tags from the output.
        
        Args:
            content: Raw content from Bedrock (str or list)
            
        Returns:
            Normalized string content with thinking tags stripped
        """
        result = ""
        
        if isinstance(content, str):
            result = content
        elif isinstance(content, list):
            # Extract text from content blocks
            text_parts = []
            for block in content:
                if isinstance(block, dict):
                    if block.get('type') == 'text':
                        text_parts.append(block.get('text', ''))
                    elif 'text' in block:
                        text_parts.append(block['text'])
                    # Skip tool_use blocks in final content
                elif isinstance(block, str):
                    text_parts.append(block)
            result = '\n'.join(text_parts).strip()
        else:
            # Fallback: convert to string
            try:
                result = json.dumps(content) if not isinstance(content, str) else content
            except:
                result = str(content)
        
        # Strip <thinking>...</thinking> tags from the output
        result = re.sub(r'<thinking>.*?</thinking>\s*', '', result, flags=re.DOTALL)
        
        return result.strip()
    
    def __init__(
        self,
        agent_type: str,
        temperature: float = 0.7,
        max_tokens: int = 4096,
        tools: Optional[List[BaseTool]] = None,
    ):
        self.agent_type = agent_type
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.tools = tools or []
        
        # Load agent metadata
        self.metadata = AGENT_METADATA.get(agent_type, {
            "name": f"{agent_type.title()} Agent",
            "role": "Agent",
            "color": "#666666",
            "avatar": "🤖",
        })
        
        # Initialize Bedrock client
        self.bedrock_client = boto3.client(
            "bedrock-runtime",
            region_name=settings.aws_region,
            aws_access_key_id=settings.aws_access_key_id,
            aws_secret_access_key=settings.aws_secret_access_key,
        )
        
        # Initialize LangChain ChatBedrock
        self.llm = ChatBedrockConverse(
            model=settings.bedrock_model_id,
            client=self.bedrock_client,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        
        # Bind tools if provided
        if self.tools:
            self.llm = self.llm.bind_tools(self.tools)
        
        # Build the prompt template
        self.prompt = self._build_prompt()
    
    @abstractmethod
    def _get_system_prompt(self) -> str:
        """Return the system prompt for this agent type"""
        pass
    
    def _build_prompt(self) -> ChatPromptTemplate:
        """Build the chat prompt template"""
        return ChatPromptTemplate.from_messages([
            ("system", self._get_system_prompt()),
            MessagesPlaceholder(variable_name="chat_history", optional=True),
            ("human", "{input}"),
        ])
    
    async def invoke(
        self,
        user_input: str,
        chat_history: Optional[List[Dict[str, str]]] = None,
        context: Optional[Dict[str, Any]] = None,
    ) -> AgentResponse:
        """
        Invoke the agent with user input and optional context.
        Handles tool calls by executing them and getting final response.
        
        Args:
            user_input: The user's message
            chat_history: Previous messages in the conversation
            context: Additional context for the agent
            
        Returns:
            AgentResponse with the agent's response and metadata
        """
        start_time = time.time()
        
        # Prepare chat history
        history_messages = []
        if chat_history:
            for msg in chat_history:
                if msg.get("role") == "user":
                    history_messages.append(HumanMessage(content=msg["content"]))
                elif msg.get("role") == "assistant":
                    history_messages.append(AIMessage(content=msg["content"]))
        
        # Prepare the prompt
        chain = self.prompt | self.llm
        
        # Invoke the chain
        try:
            response = await chain.ainvoke({
                "input": user_input,
                "chat_history": history_messages,
                **(context or {}),
            })
            
            # Track tool usage
            tools_used = []
            tool_results = []
            
            # Handle tool calls if present
            if hasattr(response, 'tool_calls') and response.tool_calls:
                # Build a map of available tools
                tool_map = {tool.name: tool for tool in self.tools}
                
                for tc in response.tool_calls:
                    tool_name = tc.get('name', '')
                    tool_args = tc.get('args', {})
                    tools_used.append(tool_name)
                    
                    # Execute the tool if it exists
                    if tool_name in tool_map:
                        try:
                            tool = tool_map[tool_name]
                            result = tool.invoke(tool_args)
                            tool_results.append({
                                "tool": tool_name,
                                "result": result,
                                "success": True
                            })
                        except Exception as tool_error:
                            tool_results.append({
                                "tool": tool_name,
                                "result": str(tool_error),
                                "success": False
                            })
                    else:
                        tool_results.append({
                            "tool": tool_name,
                            "result": f"Tool {tool_name} not found",
                            "success": False
                        })
                
                # If we have tool results, make a follow-up call to get the final response
                if tool_results:
                    tool_results_str = "\n".join([
                        f"Tool '{tr['tool']}' result: {json.dumps(tr['result']) if isinstance(tr['result'], dict) else tr['result']}"
                        for tr in tool_results
                    ])
                    
                    follow_up_input = f"""Based on the customer's request and the tool results below, provide a helpful response.

Customer Request: {user_input}

Tool Results:
{tool_results_str}

Please provide a complete, helpful response to the customer."""

                    follow_up_response = await chain.ainvoke({
                        "input": follow_up_input,
                        "chat_history": history_messages,
                        **(context or {}),
                    })
                    
                    raw_content = follow_up_response.content if hasattr(follow_up_response, 'content') else str(follow_up_response)
                    content = self._normalize_content(raw_content)
                else:
                    # Extract content from original response
                    raw_content = response.content if hasattr(response, 'content') else str(response)
                    content = self._normalize_content(raw_content)
            else:
                # No tool calls - extract content directly
                raw_content = response.content if hasattr(response, 'content') else str(response)
                content = self._normalize_content(raw_content)
            
            duration_ms = int((time.time() - start_time) * 1000)
            
            return AgentResponse(
                content=content,
                agent_name=self.metadata["name"],
                agent_role=self.metadata["role"],
                agent_color=self.metadata["color"],
                agent_avatar=self.metadata["avatar"],
                metadata={
                    "agent_type": self.agent_type,
                    "model": settings.bedrock_model_id,
                    "context": context,
                    "tool_results": tool_results if tool_results else None,
                },
                tools_used=tools_used,
                duration_ms=duration_ms,
            )
            
        except Exception as e:
            duration_ms = int((time.time() - start_time) * 1000)
            return AgentResponse(
                content=f"I apologize, but I encountered an error processing your request. Please try again or contact support. Error: {str(e)}",
                agent_name=self.metadata["name"],
                agent_role=self.metadata["role"],
                agent_color=self.metadata["color"],
                agent_avatar=self.metadata["avatar"],
                metadata={
                    "agent_type": self.agent_type,
                    "error": str(e),
                },
                tools_used=[],
                duration_ms=duration_ms,
            )
    
    def invoke_sync(
        self,
        user_input: str,
        chat_history: Optional[List[Dict[str, str]]] = None,
        context: Optional[Dict[str, Any]] = None,
    ) -> AgentResponse:
        """Synchronous version of invoke for testing"""
        import asyncio
        return asyncio.run(self.invoke(user_input, chat_history, context))


class JsonOutputAgent(BaseBedrockAgent):
    """
    Agent that outputs structured JSON responses.
    Used by Router and Sentiment agents.
    """
    
    def __init__(
        self,
        agent_type: str,
        output_schema: Dict[str, Any],
        temperature: float = 0.3,  # Lower temp for consistent JSON
        **kwargs
    ):
        self.output_schema = output_schema
        self.json_parser = JsonOutputParser()
        super().__init__(agent_type, temperature=temperature, **kwargs)
    
    async def invoke(
        self,
        user_input: str,
        chat_history: Optional[List[Dict[str, str]]] = None,
        context: Optional[Dict[str, Any]] = None,
    ) -> AgentResponse:
        """Invoke and parse JSON output"""
        start_time = time.time()
        
        # Add JSON instruction to input
        json_instruction = f"\n\nRespond ONLY with valid JSON matching this schema: {json.dumps(self.output_schema)}"
        enhanced_input = user_input + json_instruction
        
        # Get base response
        response = await super().invoke(enhanced_input, chat_history, context)
        
        # Try to parse JSON from response
        try:
            # Clean the response content
            content = response.content.strip()
            if content.startswith("```json"):
                content = content[7:]
            if content.startswith("```"):
                content = content[3:]
            if content.endswith("```"):
                content = content[:-3]
            content = content.strip()
            
            parsed_json = json.loads(content)
            response.metadata["parsed_json"] = parsed_json
            response.content = json.dumps(parsed_json, indent=2)
        except json.JSONDecodeError:
            response.metadata["json_parse_error"] = True
            response.metadata["raw_content"] = response.content
        
        return response
    
    def get_parsed_json(self, response: AgentResponse) -> Optional[Dict[str, Any]]:
        """Extract parsed JSON from response"""
        return response.metadata.get("parsed_json")
