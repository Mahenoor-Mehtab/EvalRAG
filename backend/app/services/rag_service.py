import os
import logging
import tiktoken
from langchain_groq import ChatGroq
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_core.messages import SystemMessage, HumanMessage
from app.config.settings import settings
from app.utils.chunker import chunk_text

logger = logging.getLogger(__name__)

# ---------------------------
# Config constants
# ---------------------------
MAX_CONTEXT_TOKENS = 2000
MAX_QUESTION_LENGTH = 500

# ---------------------------
# Tokenizer (exact token counting)
# ---------------------------
_encoding = tiktoken.get_encoding("cl100k_base")


def count_tokens(text: str) -> int:
    """Exact token count using tiktoken."""
    return len(_encoding.encode(text))


# ---------------------------
# Embeddings + LLM (loaded once, reused everywhere)
# ---------------------------
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

llm = ChatGroq(
    api_key=settings.GROQ_API_KEY,
    model_name="llama3-8b-8192",
    timeout=30,
    max_retries=2,
    max_tokens=500,
    temperature=0.2,
)


# ---------------------------
# Helper: truncate context using exact token count
# ---------------------------
def truncate_context(chunks: list, max_tokens: int = MAX_CONTEXT_TOKENS) -> str:
    context = ""
    total_tokens = 0

    for chunk in chunks:
        chunk_tokens = count_tokens(chunk.page_content)
        if total_tokens + chunk_tokens > max_tokens:
            break
        context += chunk.page_content + "\n"
        total_tokens += chunk_tokens

    return context


# ---------------------------
# Helper: check if a collection already exists for a doc_id
# ---------------------------
def _delete_existing_collection(doc_id: str) -> None:
    """Deletes an existing Chroma collection if it exists, to avoid duplicate data."""
    try:
        existing = Chroma(
            collection_name=doc_id,
            embedding_function=embeddings,
            persist_directory=settings.CHROMA_DB_PATH,
        )
        existing.delete_collection()
        logger.info(f"Purana collection delete kiya: {doc_id}")
    except Exception:
        # Collection pehle se exist nahi karta — ignore karo
        pass


# ---------------------------
# Store document in ChromaDB
# ---------------------------
def store_in_chromadb(text: str, doc_id: str) -> None:
    if not text or not text.strip():
        raise ValueError("PDF text empty hai — extract nahi hua")

    if not doc_id or not doc_id.strip():
        raise ValueError("Document ID invalid hai")

    try:
        chunks = chunk_text(text)

        if not chunks:
            raise ValueError("Chunks nahi bane — text too short")

        # Overwrite behavior: purana data hatao taaki duplicate na ho
        _delete_existing_collection(doc_id)

        Chroma.from_texts(
            texts=chunks,
            embedding=embeddings,
            collection_name=doc_id,
            persist_directory=settings.CHROMA_DB_PATH,
        )
        logger.info(f"ChromaDB mein store ho gaya: {doc_id} ({len(chunks)} chunks)")

    except ValueError:
        raise
    except Exception as e:
        logger.error(f"ChromaDB store error: {str(e)}")
        raise RuntimeError(f"Document store karne mein error aaya: {str(e)}")


# ---------------------------
# Get answer for a question
# ---------------------------
def get_answer(question: str, doc_id: str) -> tuple[str, list[str]]:
    # ---- Input validation ----
    if not question or not question.strip():
        raise ValueError("Question empty nahi ho sakta")

    if len(question) > MAX_QUESTION_LENGTH:
        raise ValueError(f"Question too long — max {MAX_QUESTION_LENGTH} characters allowed")

    if not doc_id or not doc_id.strip():
        raise ValueError("Document ID invalid hai")

    try:
        vectorstore = Chroma(
            collection_name=doc_id,
            embedding_function=embeddings,
            persist_directory=settings.CHROMA_DB_PATH,
        )

        # Top 3 relevant chunks
        relevant_chunks = vectorstore.similarity_search(question, k=3)

        if not relevant_chunks:
            raise RuntimeError("Document mein koi relevant content nahi mila")

        # Exact token-based context truncation
        context = truncate_context(relevant_chunks)

        messages = [
            SystemMessage(
                content=(
                    "You are a helpful assistant. Answer only from the given context. "
                    "If the answer is not in the context, say "
                    "'I don't know based on the document.'"
                )
            ),
            HumanMessage(content=f"Context: {context}\n\nQuestion: {question}"),
        ]

        response = llm.invoke(messages)

        if not response or not response.content:
            raise RuntimeError("LLM ne empty response diya")

        return response.content, [chunk.page_content for chunk in relevant_chunks]

    except ValueError:
        raise
    except Exception as e:
        error_msg = str(e).lower()

        if "timeout" in error_msg:
            logger.error(f"Groq API timeout: {str(e)}")
            raise RuntimeError("AI response timeout — dobara try karo")

        logger.error(f"Answer generate error: {str(e)}")
        raise RuntimeError(f"Answer generate karne mein error: {str(e)}")