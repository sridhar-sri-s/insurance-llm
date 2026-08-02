import os
from openai import OpenAI
from dotenv import load_dotenv
from chromadb import PersistentClient
from pydantic import BaseModel
from pathlib import Path


load_dotenv(override=True)

DB_NAME = str(Path(__file__).parent.parent / "preprocessed_db")
collection_name = "docs"
embedding_model = "openai/text-embedding-3-large"
CHAT_MODEL = "openai/gpt-4o-mini"
RETRIEVAL_K = 6

# Use OpenRouter for everything — supports both embeddings and chat
api_key = os.environ.get("OPENROUTER_API_KEY")
if api_key:
    # Strip spaces, newlines, carriage returns, and quotes
    api_key = api_key.strip().replace("\n", "").replace("\r", "").strip("'\"")

openai = OpenAI(
    api_key=api_key,
    base_url="https://openrouter.ai/api/v1",
)

chroma = PersistentClient(path=DB_NAME)
collection = chroma.get_or_create_collection(collection_name)

SYSTEM_PROMPT = """
You are a knowledgeable, friendly assistant representing the company Insurellm.
You are chatting with a user about Insurellm.
Your answer will be evaluated for accuracy, relevance and completeness.
If you don't know the answer, say so.
For context, here are specific extracts from the Knowledge Base that might be directly relevant to the user's question:
{context}

With this context, please answer the user's question. Be accurate, relevant and complete.
"""


class Result(BaseModel):
    page_content: str
    metadata: dict


def fetch_context(question: str) -> list[Result]:
    """Embed question and search the vector DB."""
    query_vector = openai.embeddings.create(
        model=embedding_model, input=[question]
    ).data[0].embedding
    results = collection.query(query_embeddings=[query_vector], n_results=RETRIEVAL_K)
    chunks = []
    for doc, meta in zip(results["documents"][0], results["metadatas"][0]):
        chunks.append(Result(page_content=doc, metadata=meta))
    return chunks


def make_messages(question: str, history: list[dict], chunks: list[Result]) -> list[dict]:
    """Build the message list for the LLM."""
    context = "\n\n".join(
        f"Extract from {c.metadata['source'].replace('/Users/naman/', '/Users/udhayan/') if isinstance(c.metadata.get('source'), str) else c.metadata.get('source')}:\n{c.page_content}" for c in chunks
    )
    system = SYSTEM_PROMPT.format(context=context)
    messages = [{"role": "system", "content": system}]
    messages.extend(history)
    messages.append({"role": "user", "content": question})
    return messages


def answer_question(question: str, history: list[dict] = []) -> tuple[str, list]:
    """
    Answer a question using RAG.
    Returns (answer_text, retrieved_chunks).
    Simple 2-step pipeline: embed → search → answer.
    """
    chunks = fetch_context(question)
    messages = make_messages(question, history, chunks)
    response = openai.chat.completions.create(
        model=CHAT_MODEL,
        messages=messages,
        timeout=30,
    )
    return response.choices[0].message.content, chunks
