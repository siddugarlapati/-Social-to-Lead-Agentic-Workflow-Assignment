"""
LLM and Embeddings configuration.

Supports multiple providers based on environment variables:
  - OPENAI_API_KEY  -> uses GPT-4o-mini
  - GEMINI_API_KEY  -> uses Gemini 1.5 Flash
  - (default)       -> uses Ollama llama3.2 locally

Set the API key in a .env file or export it in your shell.
"""

import os
from dotenv import load_dotenv

load_dotenv()


def get_llm():
    """Get the LLM instance based on available API keys."""

    openai_key = os.getenv("OPENAI_API_KEY")
    gemini_key = os.getenv("GEMINI_API_KEY")

    if openai_key:
        from langchain_openai import ChatOpenAI
        print("[Config] Using OpenAI GPT-4o-mini")
        return ChatOpenAI(
            model="gpt-4o-mini",
            temperature=0.3,
            api_key=openai_key,
        )

    if gemini_key:
        from langchain_google_genai import ChatGoogleGenerativeAI
        print("[Config] Using Gemini 1.5 Flash")
        return ChatGoogleGenerativeAI(
            model="gemini-1.5-flash",
            temperature=0.3,
            google_api_key=gemini_key,
        )

    # default: local Ollama
    from langchain_ollama import ChatOllama
    print("[Config] Using Ollama llama3.2 (local)")
    return ChatOllama(
        model="llama3.2:3b",
        temperature=0.3,
        base_url="http://localhost:11434",
    )


def get_embeddings():
    """Get the embeddings model based on available API keys."""

    openai_key = os.getenv("OPENAI_API_KEY")
    gemini_key = os.getenv("GEMINI_API_KEY")

    if openai_key:
        from langchain_openai import OpenAIEmbeddings
        print("[Config] Using OpenAI Embeddings")
        return OpenAIEmbeddings(api_key=openai_key)

    if gemini_key:
        from langchain_google_genai import GoogleGenerativeAIEmbeddings
        print("[Config] Using Gemini Embeddings")
        return GoogleGenerativeAIEmbeddings(
            model="models/embedding-001",
            google_api_key=gemini_key,
        )

    # default: Ollama embeddings
    from langchain_ollama import OllamaEmbeddings
    print("[Config] Using Ollama Embeddings (local)")
    return OllamaEmbeddings(
        model="llama3.2:3b",
        base_url="http://localhost:11434",
    )
