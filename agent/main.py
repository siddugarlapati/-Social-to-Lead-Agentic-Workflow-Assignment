"""
Main entry point for the AutoStream LangGraph agent.

Builds an actual LangGraph StateGraph with:
- Intent classification node
- Greeting node
- RAG retrieval + response node
- Lead collection node
- Tool execution node

Conditional edges route the flow based on classified intent and state.
"""

import sys
from typing import Optional, Literal
from langgraph.graph import StateGraph, END
from langchain_core.messages import HumanMessage, AIMessage

from .state import AgentState, create_initial_state
from .nodes import (
    classify_intent_node,
    greeting_node,
    rag_response_node,
    lead_collection_node,
    tool_execution_node,
)


def route_after_intent(state: AgentState) -> Literal["greeting_node", "rag_response_node", "lead_collection_node"]:
    """Route to the correct node based on classified intent and state."""
    # if we're in the middle of collecting lead info, stay in lead flow
    if state.get("collecting_lead"):
        return "lead_collection_node"

    intent = state.get("intent", "greeting")

    if intent == "greeting":
        return "greeting_node"
    elif intent == "high_intent":
        return "lead_collection_node"
    else:
        return "rag_response_node"


def route_after_lead(state: AgentState) -> Literal["tool_execution_node", "__end__"]:
    """After lead collection, check if we should capture the lead."""
    name = state.get("lead_name")
    email = state.get("lead_email")
    platform = state.get("lead_platform")

    if name and email and platform and not state.get("lead_captured"):
        return "tool_execution_node"
    return END


def build_graph() -> StateGraph:
    """Build the LangGraph StateGraph for the agent."""
    graph = StateGraph(AgentState)

    # add nodes
    graph.add_node("classify_intent", classify_intent_node)
    graph.add_node("greeting_node", greeting_node)
    graph.add_node("rag_response_node", rag_response_node)
    graph.add_node("lead_collection_node", lead_collection_node)
    graph.add_node("tool_execution_node", tool_execution_node)

    # set entry point
    graph.set_entry_point("classify_intent")

    # conditional routing after intent classification
    graph.add_conditional_edges(
        "classify_intent",
        route_after_intent,
        {
            "greeting_node": "greeting_node",
            "rag_response_node": "rag_response_node",
            "lead_collection_node": "lead_collection_node",
        }
    )

    # terminal edges
    graph.add_edge("greeting_node", END)
    graph.add_edge("rag_response_node", END)

    # lead collection -> check if tool should fire
    graph.add_conditional_edges(
        "lead_collection_node",
        route_after_lead,
        {
            "tool_execution_node": "tool_execution_node",
            END: END,
        }
    )
    graph.add_edge("tool_execution_node", END)

    return graph


# compile the graph once
_compiled_graph = None

def get_compiled_graph():
    """Get or create the compiled LangGraph."""
    global _compiled_graph
    if _compiled_graph is None:
        graph = build_graph()
        _compiled_graph = graph.compile()
    return _compiled_graph


def run_agent(user_input: str, initial_state: Optional[AgentState] = None) -> AgentState:
    """Run the agent graph with user input.
    
    Args:
        user_input: the user's message text
        initial_state: existing conversation state (or None for fresh start)
    
    Returns:
        Updated agent state after processing
    """
    if initial_state is None:
        state = create_initial_state()
    else:
        state = dict(initial_state)  # make a copy

    # add user message to state
    state["messages"] = list(state.get("messages", [])) + [HumanMessage(content=user_input)]

    # if lead was already captured, reset for new conversation
    if state.get("lead_captured"):
        state = create_initial_state()
        state["messages"] = [HumanMessage(content=user_input)]

    # run the graph
    compiled = get_compiled_graph()
    result = compiled.invoke(state)

    return result


# --- CLI interface ---

def chat():
    """Interactive chat loop for terminal usage."""
    print("=" * 60)
    print("  AutoStream AI Agent")
    print("  Powered by LangGraph + Ollama (llama3.2)")
    print("=" * 60)
    print("Type 'quit' or 'exit' to end the conversation")
    print("-" * 60)
    print()

    state = create_initial_state()

    # initial greeting
    print("Agent: Hey there! 👋 Welcome to AutoStream!")
    print("       I'm here to help you with our video editing tools.")
    print("       Ask me about pricing, features, or how to get started!")
    print()

    while True:
        try:
            user_input = input("You: ").strip()

            if user_input.lower() in ["quit", "exit", "q"]:
                print("\nAgent: Thanks for chatting! Have a great day! 👋")
                break

            if not user_input:
                continue

            state = run_agent(user_input, state)

            # get the last AI message
            messages = state.get("messages", [])
            ai_messages = [m for m in messages if isinstance(m, AIMessage)]
            if ai_messages:
                print(f"\nAgent: {ai_messages[-1].content}\n")

            # check if lead was captured
            if state.get("lead_captured"):
                print("[Lead capture completed!]")
                print()
                state = create_initial_state()

        except KeyboardInterrupt:
            print("\n\nAgent: Thanks for chatting! Have a great day! 👋")
            break
        except Exception as e:
            print(f"\nError: {e}")
            print("Please try again.\n")


def test_conversation():
    """Run a demo conversation to verify the agent works."""
    print("Running test conversation...")
    print("-" * 40)

    test_inputs = [
        "Hi, tell me about your pricing",
        "What features does the Pro plan include?",
        "That sounds good, I want to try the Pro plan for my YouTube channel",
        "John",
        "john@example.com",
        "YouTube",
    ]

    state = create_initial_state()

    for user_input in test_inputs:
        print(f"\nYou: {user_input}")
        state = run_agent(user_input, state)

        messages = state.get("messages", [])
        ai_messages = [m for m in messages if isinstance(m, AIMessage)]
        if ai_messages:
            print(f"Agent: {ai_messages[-1].content}")

        if state.get("lead_captured"):
            print("\n[Lead captured successfully!]")
            break

    print("-" * 40)
    print("Test conversation completed!")


def main():
    """Main entry point."""
    if len(sys.argv) > 1 and sys.argv[1] == "--chat":
        chat()
    elif len(sys.argv) > 1 and sys.argv[1] == "--test":
        test_conversation()
    else:
        print("AutoStream AI Agent")
        print("  --chat    Interactive chat mode")
        print("  --test    Run test conversation")
        chat()


if __name__ == "__main__":
    main()