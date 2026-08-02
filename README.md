---
title: Insurellm Expert Assistant
emoji: 🏢
colorFrom: blue
colorTo: purple
sdk: gradio
sdk_version: 5.0.0
app_file: app.py
pinned: false
short_description: AI-powered Q&A chatbot for Insurellm using RAG
---

# 🏢 Insurellm Expert Assistant

An AI-powered **Retrieval-Augmented Generation (RAG)** chatbot that answers questions about the fictional insurance tech company **Insurellm**.

## Features
- 💬 Conversational Q&A with chat history
- 🔍 Semantic vector search over company documents (employees, products, contracts, culture)
- 🧠 Advanced RAG pipeline: query rewriting + LLM re-ranking
- 📚 Real-time context display — see exactly which documents were retrieved

## Tech Stack
- **Vector DB**: ChromaDB with OpenAI `text-embedding-3-large` embeddings
- **LLM**: GPT-4.1-mini via OpenRouter
- **Framework**: LangChain + LiteLLM
- **UI**: Gradio

## Try It Out
Ask questions like:
- *"What products does Insurellm offer?"*
- *"Tell me about Carllm"*
- *"Who are the key employees at Insurellm?"*
- *"What is Insurellm's company culture like?"*
