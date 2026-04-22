# AutoStream Conversational AI Agent - Specification

## 1. Project Overview

- **Project Name**: AutoStream Conversational AI Agent
- **Type**: Conversational AI Agent with RAG and Tool Execution
- **Core Functionality**: An AI-powered agent that answers product questions using RAG, identifies user intent, and captures leads for AutoStream (automated video editing SaaS)
- **Target Users**: Content creators interested in AutoStream's video editing tools

## 2. Agent Capabilities Specification

### 2.1 Intent Classification

The agent must classify user intent into:
1. **Casual greeting** - Hi/hello, how are you, etc.
2. **Product/Pricing inquiry** - Questions about features, pricing, plans
3. **High-intent lead** - Ready to sign up, want to purchase, "I want to try", "sign me up"

### 2.2 RAG-Powered Knowledge Retrieval

**Knowledge Base Data** (stored in `knowledge_base.json`):
```json
{
  "pricing": [
    {
      "plan": "Basic",
      "price": "$29/month",
      "videos": "10 videos/month",
      "resolution": "720p"
    },
    {
      "plan": "Pro",
      "price": "$79/month",
      "videos": "Unlimited videos",
      "resolution": "4K resolution",
      "features": ["AI captions"]
    }
  ],
  "policies": [
    {"policy": "Refunds", "detail": "No refunds after 7 days"},
    {"policy": "Support", "detail": "24/7 support available only on Pro plan"}
  ]
}
```

### 2.3 Tool Execution - Lead Capture

**Trigger Condition**: User shows high intent AND all three fields collected

**Required Fields**:
- Name (string)
- Email (string)
- Platform (YouTube, Instagram, TikTok, etc.)

**Mock Function**:
```python
def mock_lead_capture(name: str, email: str, platform: str):
    print(f"Lead captured successfully: {name}, {email}, {platform}")
```

## 3. Technical Architecture

### 3.1 Stack

- **Language**: Python 3.9+
- **Framework**: LangGraph (preferred) or LangChain
- **LLM**: GPT-4o-mini (via OpenAI) or Gemini 1.5 Flash
- **State Management**: LangGraph State with conversation history buffer

### 3.2 State Structure

```python
class AgentState(TypedDict):
    messages: List[BaseMessage]  # Conversation history
    intent: Optional[str]       # Current detected intent
    lead_info: Optional[dict]  # {"name": "", "email": "", "platform": ""}
    lead_captured: bool         # Whether lead was captured
    context: Optional[str]    # Retrieved knowledge context
```

### 3.3 Node Flow

1. ** greet_node ** - Handle greetings
2. ** intent_classifier_node ** - Classify user intent
3. ** rag_retrieval_node ** - Retrieve knowledge if needed
4. ** lead_collection_node ** - Collect lead info if high intent
5. ** tool_execution_node ** - Execute lead capture tool

## 4. Conversation Flow

```
User: "Hi, tell me about your pricing" → Intent: Product Inquiry → RAG → Response with pricing

User: "That sounds good, I want to try the Pro plan" → Intent: High Lead → Collect Name

User: "John" → Store Name → Collect Email

User: "john@example.com" → Store Email → Collect Platform

User: "YouTube" → Store Platform → Call mock_lead_capture() → Success Message
```

## 5. Acceptance Criteria

- [ ] Agent correctly classifies intent (greeting/product inquiry/high intent)
- [ ] RAG returns accurate pricing information
- [ ] Lead capture only triggers after all 3 fields collected
- [ ] State maintained across 5-6 conversation turns
- [ ] Mock API called with correct parameters
- [ ] Clean code structure with proper modules
- [ ] requirements.txt includes all dependencies
- [ ] README.md with running instructions and architecture

## 6. File Structure

```
/assignment/
├── SPEC.md
├── requirements.txt
├── README.md
├── knowledge_base.json
├── agent/
│   ├── __init__.py
│   ├── state.py
│   ├── nodes.py
│   ├── tools.py
│   └── main.py
└── tests/
    └── test_agent.py
```