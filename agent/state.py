"""
State definition for the AutoStream LangGraph agent.

Uses TypedDict to define the state schema that flows
through the LangGraph nodes.
"""

from typing import TypedDict, List, Optional, Annotated
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages


class AgentState(TypedDict):
    """State for the AutoStream Conversational AI Agent.
    
    Attributes:
        messages: conversation history (uses add_messages reducer for appending)
        intent: classified intent of current user message
        rag_context: retrieved context from knowledge base
        lead_name: collected lead name
        lead_email: collected lead email
        lead_platform: collected creator platform
        lead_captured: flag indicating lead was successfully captured
        collecting_lead: flag indicating we're in lead collection mode
        turn_count: number of conversation turns for state tracking
    """
    messages: Annotated[List[BaseMessage], add_messages]
    intent: Optional[str]
    rag_context: Optional[str]
    lead_name: Optional[str]
    lead_email: Optional[str]
    lead_platform: Optional[str]
    lead_captured: bool
    collecting_lead: bool
    turn_count: int


def create_initial_state() -> AgentState:
    """Create the initial state for the agent."""
    return {
        "messages": [],
        "intent": None,
        "rag_context": None,
        "lead_name": None,
        "lead_email": None,
        "lead_platform": None,
        "lead_captured": False,
        "collecting_lead": False,
        "turn_count": 0,
    }