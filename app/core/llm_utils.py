from functools import lru_cache

from langchain_core.embeddings import Embeddings

from app.config import settings

SYSTEM_PROMPT = """You are an AI knowledge assistant. Answer the user's question based on the provided context.

When answering, cite the source filename for each piece of information you use.
If the context does not contain enough information to answer the question, say so clearly.

Context:
{context}"""


@lru_cache(maxsize=1)
def get_llm():
    if settings.llm_provider == "ollama":
        from langchain_ollama import ChatOllama
        return ChatOllama(
            model=settings.ollama_model,
            base_url=settings.ollama_base_url,
            temperature=0,
            keep_alive=settings.ollama_keep_alive,
            num_predict=settings.answer_max_tokens,
        )
    if settings.llm_provider == "anthropic":
        try:
            from langchain_anthropic import ChatAnthropic
            return ChatAnthropic(
                model=settings.anthropic_model,
                anthropic_api_key=settings.anthropic_api_key,
                temperature=0,
                max_tokens=settings.answer_max_tokens,
            )
        except ImportError:
            raise ImportError("Install langchain-anthropic to use Anthropic models")
    from langchain_openai import ChatOpenAI
    return ChatOpenAI(
        model=settings.openai_model,
        openai_api_key=settings.openai_api_key,
        temperature=0,
        max_tokens=settings.answer_max_tokens,
    )


@lru_cache(maxsize=1)
def get_embeddings() -> Embeddings:
    if settings.embeddings_provider == "ollama":
        from langchain_ollama import OllamaEmbeddings
        return OllamaEmbeddings(
            model=settings.ollama_embedding_model,
            base_url=settings.ollama_base_url,
        )
    if settings.embeddings_provider == "huggingface":
        from langchain_community.embeddings import HuggingFaceEmbeddings
        return HuggingFaceEmbeddings(model_name=settings.embedding_model)
    from langchain_openai import OpenAIEmbeddings
    return OpenAIEmbeddings(
        model=settings.embedding_model,
        openai_api_key=settings.openai_api_key,
    )
