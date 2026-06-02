from app.graph.state import QueryState
from app.graph.query_graph import query_graph


def answer_question(question: str) -> dict:
    state: QueryState = {
        "question": question,
        "retrieved_docs": [],
        "context": "",
        "answer": "",
        "sources": [],
    }
    result = query_graph.invoke(state)
    return {
        "answer": result["answer"],
        "sources": result["sources"],
    }
