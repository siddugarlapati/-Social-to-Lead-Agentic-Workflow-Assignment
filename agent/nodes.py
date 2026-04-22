"""
LangGraph node functions for the AutoStream agent.

Each function is a node in the LangGraph StateGraph.
Uses Ollama (llama3.2:3b) for intent classification and response generation.
"""

import re
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from .state import AgentState
from .rag import get_rag_pipeline
from .tools import mock_lead_capture


# LLM instance (local Ollama)
llm = ChatOllama(
    model="llama3.2:3b",
    temperature=0.3,
    base_url="http://localhost:11434",
)


# --- Intent Classification Node ---

INTENT_SYSTEM_PROMPT = """You are an intent classifier for AutoStream, a video editing SaaS product.
Classify the user message into exactly ONE of these categories:

- greeting: casual hello, hi, hey, good morning, etc.
- product_inquiry: questions about pricing, plans, features, refund, support, comparisons
- high_intent: user wants to sign up, buy, subscribe, try a plan, get started, purchase

Respond with ONLY the category name, nothing else."""


def classify_intent_node(state: AgentState) -> dict:
    """Classify the intent of the latest user message using LLM."""
    messages = state["messages"]
    if not messages:
        return {"intent": "greeting"}

    last_msg = messages[-1]
    user_text = last_msg.content if hasattr(last_msg, "content") else str(last_msg)

    # quick keyword pre-check for speed (fallback to LLM if ambiguous)
    user_lower = user_text.lower().strip()

    # obvious greetings
    if user_lower in ["hi", "hello", "hey", "howdy", "yo", "sup"]:
        return {"intent": "greeting", "turn_count": state.get("turn_count", 0) + 1}

    # use LLM for classification
    try:
        response = llm.invoke([
            SystemMessage(content=INTENT_SYSTEM_PROMPT),
            HumanMessage(content=f"User message: {user_text}")
        ])
        intent_text = response.content.strip().lower()

        # parse LLM response
        if "high_intent" in intent_text or "high intent" in intent_text:
            intent = "high_intent"
        elif "product" in intent_text or "inquiry" in intent_text:
            intent = "product_inquiry"
        elif "greeting" in intent_text:
            intent = "greeting"
        else:
            intent = "product_inquiry"  # default to product inquiry

    except Exception as e:
        print(f"[Intent] LLM error: {e}, falling back to keyword match")
        intent = _keyword_classify(user_lower)

    return {"intent": intent, "turn_count": state.get("turn_count", 0) + 1}


def _keyword_classify(text: str) -> str:
    """Fallback keyword-based intent classification."""
    high_kw = ["sign up", "subscribe", "buy", "purchase", "want to try",
               "get started", "i'm ready", "count me in", "i'll take", "interested in"]
    product_kw = ["pricing", "price", "plan", "feature", "cost", "how much",
                  "refund", "support", "4k", "720p", "basic", "pro"]
    greeting_kw = ["hi", "hello", "hey", "good morning", "good evening"]

    for kw in high_kw:
        if kw in text:
            return "high_intent"
    for kw in product_kw:
        if kw in text:
            return "product_inquiry"
    for kw in greeting_kw:
        if kw in text:
            return "greeting"
    return "product_inquiry"


# --- Greeting Node ---

def greeting_node(state: AgentState) -> dict:
    """Handle greeting messages."""
    response = ("Hey! 👋 Nice to hear from you! "
                "I'm here to help with anything about AutoStream — "
                "just ask away!")

    return {"messages": [AIMessage(content=response)]}


# --- RAG Retrieval + Response Node ---

RAG_RESPONSE_PROMPT = """You are a helpful sales assistant for AutoStream, an automated video editing SaaS platform for content creators.

Use the following context from our knowledge base to answer the user's question. Be conversational, helpful, and accurate. Keep the response concise but informative. If the context doesn't cover the question, say you're not sure but offer to help with something else.

Do NOT make up information that isn't in the context.

Context from knowledge base:
{context}

Conversation history:
{history}

User's latest question: {question}

Respond naturally as a helpful assistant:"""


def rag_response_node(state: AgentState) -> dict:
    """Retrieve context from knowledge base and generate LLM response."""
    messages = state["messages"]
    last_msg = messages[-1]
    user_text = last_msg.content if hasattr(last_msg, "content") else str(last_msg)

    # retrieve relevant context using RAG
    rag = get_rag_pipeline()
    context = rag.retrieve(user_text, top_k=3)

    # build conversation history string (last few turns)
    history_parts = []
    recent_msgs = messages[-6:]  # keep last 6 messages for context
    for msg in recent_msgs:
        role = "User" if isinstance(msg, HumanMessage) else "Assistant"
        content = msg.content if hasattr(msg, "content") else str(msg)
        history_parts.append(f"{role}: {content}")
    history_str = "\n".join(history_parts) if history_parts else "No prior conversation."

    # generate response using LLM with RAG context
    try:
        prompt = RAG_RESPONSE_PROMPT.format(
            context=context,
            history=history_str,
            question=user_text
        )
        response = llm.invoke([HumanMessage(content=prompt)])
        answer = response.content.strip()
    except Exception as e:
        print(f"[RAG Response] LLM error: {e}")
        # fallback to raw context
        answer = context if context else "I'm having trouble right now. Could you try asking again?"

    return {
        "messages": [AIMessage(content=answer)],
        "rag_context": context,
    }


# --- Lead Collection Node ---

def lead_collection_node(state: AgentState) -> dict:
    """Collect lead information step by step."""
    messages = state["messages"]
    last_msg = messages[-1]
    user_text = last_msg.content if hasattr(last_msg, "content") else str(last_msg)

    lead_name = state.get("lead_name")
    lead_email = state.get("lead_email")
    lead_platform = state.get("lead_platform")

    # step 1: if just detected high intent, ask for name
    if not state.get("collecting_lead"):
        response = ("Awesome, let's get you set up! "
                     "Can I grab your name real quick?")
        return {
            "messages": [AIMessage(content=response)],
            "collecting_lead": True,
        }

    # step 2: collect name
    if lead_name is None:
        name = user_text.strip()
        if _is_valid_name(name):
            response = f"Nice to meet you, {name}! 😊\nCould you share your email address?"
            return {
                "messages": [AIMessage(content=response)],
                "lead_name": name,
            }
        else:
            response = "Could you please tell me your name so I can set up your account?"
            return {"messages": [AIMessage(content=response)]}

    # step 3: collect email
    if lead_email is None:
        email = user_text.strip()
        if _is_valid_email(email):
            response = (f"Got it! And which platform do you primarily create content on?\n"
                        f"(e.g., YouTube, Instagram, TikTok)")
            return {
                "messages": [AIMessage(content=response)],
                "lead_email": email,
            }
        else:
            response = f"Hmm, that doesn't look like a valid email. Could you double-check and share your email address?"
            return {"messages": [AIMessage(content=response)]}

    # step 4: collect platform
    if lead_platform is None:
        platform = user_text.strip()
        return {
            "lead_platform": platform,
        }

    return {}


# --- Tool Execution Node ---

def tool_execution_node(state: AgentState) -> dict:
    """Execute the mock_lead_capture tool once all details are collected."""
    name = state.get("lead_name")
    email = state.get("lead_email")
    platform = state.get("lead_platform")

    if name and email and platform:
        # call the mock API
        result = mock_lead_capture(name, email, platform)

        response = (f"✅ {result}\n\n"
                     f"Awesome, {name}! You're all set. Our team will reach out to you "
                     f"at {email} to help you get started with AutoStream for your "
                     f"{platform} content.\n\n"
                     f"Welcome aboard! 🚀 Is there anything else I can help with?")
        return {
            "messages": [AIMessage(content=response)],
            "lead_captured": True,
            "collecting_lead": False,
        }

    return {}


# --- Helper functions ---

def _is_valid_email(email: str) -> bool:
    """Validate email format."""
    pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    return bool(re.match(pattern, email.strip()))


def _is_valid_name(name: str) -> bool:
    """Validate name format."""
    name = name.strip()
    if len(name) < 2 or len(name) > 50:
        return False
    # allow letters, spaces, hyphens, apostrophes
    if not re.match(r"^[a-zA-Z][a-zA-Z\s\-']+$", name):
        return False
    return True