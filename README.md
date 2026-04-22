# AutoStream Conversational AI Agent

This is a conversational AI agent I built for AutoStream, which is a SaaS product that provides automated video editing tools for content creators. The agent can understand what users are asking, answer product questions using a knowledge base (RAG), detect when someone is interested in signing up, and then collect their info to capture them as a lead.

I used LangGraph with a local Ollama model (llama3.2) so everything runs locally without needing any API keys.

## What It Does

1. **Intent Detection**: The agent figures out if the user is just saying hi, asking about the product, or actually ready to sign up. It uses the LLM to classify this instead of just keyword matching.

2. **RAG Knowledge Retrieval**: When someone asks about pricing or features, the agent searches through a local knowledge base using FAISS vector embeddings and pulls out the relevant info. Then it passes that context to the LLM to generate a natural sounding answer.

3. **Lead Capture Flow**: When the agent detects high intent (like "I want to try the Pro plan"), it starts collecting the user's name, email, and platform one by one. Only after getting all three does it call the `mock_lead_capture()` function.

4. **Conversation Memory**: The agent keeps track of the full conversation across multiple turns so it doesn't lose context.

## Tech Stack

| Component | Technology |
|-----------|------------|
| Language | Python 3.9+ |
| Framework | LangGraph (LangChain) |
| LLM | llama3.2:3b via Ollama (local) |
| Vector Store | FAISS |
| Embeddings | Ollama Embeddings |
| Web Server | Flask |
| Frontend | HTML/CSS/JS |

## Prerequisites

You need Python 3.9 or higher and Ollama installed on your machine. Make sure you have the llama3.2 model pulled.

## How to Run

First clone the repo and set up a virtual environment:

```bash
git clone <repo url>
cd assignment
python3 -m venv venv
source venv/bin/activate
```

Install the dependencies:

```bash
pip install -r requirements.txt
```

### Choosing an LLM Provider

The agent supports multiple LLM providers. By default it uses Ollama locally, but you can switch to OpenAI or Gemini by setting an API key.

**Option 1: Local Ollama (default, no API key needed)**

```bash
ollama serve
ollama pull llama3.2:3b
```

**Option 2: OpenAI (GPT-4o-mini)**

Create a `.env` file in the project root:
```
OPENAI_API_KEY=sk-your-key-here
```

**Option 3: Google Gemini (Gemini 1.5 Flash)**

Create a `.env` file in the project root:
```
GEMINI_API_KEY=your-key-here
```

The agent auto detects which key is set and picks the right provider. If you set both, it prefers OpenAI. Check `.env.example` for reference.

Then run the web app:

```bash
python3 app.py
```

Open http://localhost:5001 in your browser and start chatting.

You can also run it in the terminal:

```bash
python -m agent.main --chat
```

Or run the automated test conversation:

```bash
python -m agent.main --test
```

## Project Structure

```
.
├── agent/
│   ├── __init__.py          # package init
│   ├── state.py             # LangGraph state definition
│   ├── nodes.py             # all the graph nodes (intent, rag, lead collection, etc)
│   ├── rag.py               # RAG pipeline with FAISS + Ollama embeddings
│   ├── tools.py             # mock_lead_capture tool
│   └── main.py              # builds the LangGraph StateGraph and runs it
├── templates/
│   └── index.html           # chat UI frontend
├── knowledge_base.md         # knowledge base in markdown (used for RAG chunking)
├── knowledge_base.json       # knowledge base in JSON format
├── faiss_index/              # auto generated FAISS index (created on first run)
├── app.py                    # Flask server
├── requirements.txt          # dependencies
└── README.md
```

## Architecture

### Why I Chose LangGraph

I went with LangGraph because it lets you build the agent as a proper state machine with a directed graph. Each step (intent classification, RAG retrieval, lead collection, tool execution) is its own node in the graph, and the routing between them is handled by conditional edges. This is way cleaner than trying to stuff everything into one big prompt or chain.

The main advantage is that the flow is explicit. You can look at the graph and immediately see: user message goes to intent classification, then depending on the intent it routes to either the greeting handler, the RAG response generator, or the lead collection flow. If lead collection finishes with all 3 fields, it routes to the tool execution node. This made debugging a lot easier compared to when I was trying to do it all in one function.

### How State Works

The state is a TypedDict called `AgentState` that gets passed through every node in the graph. It holds the message history, current intent, any RAG context that was retrieved, and the lead info fields (name, email, platform). LangGraph has this nice `add_messages` annotation that automatically handles appending new messages to the list instead of overwriting it.

On the Flask side, I keep a dictionary of session states keyed by session ID. Each time a user sends a message, I pull their state, run the graph with it, and save the updated state back. This way conversation context persists across turns.

### RAG Implementation

For RAG, I load the knowledge base (both markdown and JSON files), chunk it using `RecursiveCharacterTextSplitter` with 500 char chunks, generate embeddings using Ollama, and store them in a FAISS vector index. When a user asks a question, I do a similarity search to find the top 3 most relevant chunks and pass those as context to the LLM along with the user's question. The LLM then generates a response grounded in the actual knowledge base data instead of making stuff up.

The FAISS index gets saved to disk after the first build so it doesn't have to re embed everything on restart.

## WhatsApp Integration

If I had to deploy this on WhatsApp, I would use the WhatsApp Cloud API with webhooks. The basic idea is:

```
User sends message on WhatsApp
    → WhatsApp Cloud API receives it
    → Sends a POST request to my webhook endpoint
    → My Flask server processes it through the agent
    → Sends the response back via WhatsApp API
    → User sees the reply on WhatsApp
```

The steps would be:

1. Set up a WhatsApp Business Account on Meta's developer portal and get the API tokens.

2. Add a `/webhook` endpoint to the Flask app. This needs to handle GET requests for verification (Meta sends a challenge token) and POST requests for incoming messages.

3. Use the user's phone number as the session ID so each person gets their own conversation state, same way the web app uses browser session IDs.

4. After the agent processes a message, send the reply back using the WhatsApp Cloud API endpoint (`POST /v17.0/{phone_number_id}/messages`).

5. Deploy the Flask app on something like AWS or Render with HTTPS, and register the public URL as the webhook in Meta's dashboard. For local testing you can use ngrok.

6. Add some rate limiting and error handling since WhatsApp has throughput limits.

## License

MIT License
