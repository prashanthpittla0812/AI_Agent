from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langgraph.graph import StateGraph

from app.graph.state import QueryState
from app.storage.vector_store import vector_store
from app.core.llm_utils import get_llm, SYSTEM_PROMPT

ANSWER_PROMPT = ChatPromptTemplate.from_messages([
    ("system", SYSTEM_PROMPT),
    ("human", "{question}"),
])


def retrieve(state: QueryState) -> dict:
    docs = vector_store.similarity_search(state["question"])
    return {"retrieved_docs": docs}


def format_context(state: QueryState) -> dict:
    context = "\n\n".join(doc.page_content for doc in state["retrieved_docs"])
    return {"context": context, "sources": _extract_sources(state["retrieved_docs"])}


def _extract_sources(docs) -> list[dict]:
    sources = []
    seen = set()
    for doc in docs:
        filename = doc.metadata.get("filename", "Unknown")
        if filename not in seen:
            seen.add(filename)
            sources.append({
                "filename": filename,
                "file_type": doc.metadata.get("file_type", ""),
                "content": doc.page_content[:500],
            })
    return sources


def generate_answer(state: QueryState) -> dict:
    if not state["retrieved_docs"]:
        return {
            "answer": (
                "I could not find any indexed document content to answer from. "
                "If you recently changed embedding models or reset the index, upload the file again and ask the question once it finishes indexing."
            )
        }

    llm = get_llm()
    chain = (
        {"context": lambda _: state["context"], "question": RunnablePassthrough()}
        | ANSWER_PROMPT
        | llm
        | StrOutputParser()
    )

    answer = chain.invoke(state["question"])
    return {"answer": answer}


def build_query_graph() -> StateGraph:
    graph = StateGraph(QueryState)

    graph.add_node("retrieve", retrieve)
    graph.add_node("format_context", format_context)
    graph.add_node("generate_answer", generate_answer)

    graph.set_entry_point("retrieve")
    graph.add_edge("retrieve", "format_context")
    graph.add_edge("format_context", "generate_answer")
    graph.add_edge("generate_answer", "__end__")

    return graph.compile()


query_graph = build_query_graph()
