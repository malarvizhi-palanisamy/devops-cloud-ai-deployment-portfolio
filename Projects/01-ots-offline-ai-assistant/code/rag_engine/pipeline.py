
from rag_engine.prompt import build_prompt
from rag_engine.llm import ask_llm
from rag_engine.reranker import rerank_documents
from langsmith import traceable

NO_MANUALS_ANSWER = (
    "This information is not available "
    "in the approved manuals."
)

@traceable(name="OTS RAG Pipeline")
def _run_rag(question, retriever):
    """
    Shared RAG execution.

    Returns:
        answer: Generated answer or fallback.
        docs: Reranked documents.
        context: Context passed to the LLM.
    """

    # 1. Retrieve chunks permitted by the retriever's filter.
    retrieved_docs = retriever.invoke(question)

    # 2. Stop if retrieval returns no documents.
    if not retrieved_docs:
        return NO_MANUALS_ANSWER, [], ""

    # 3. Rerank retrieved documents.
    docs = rerank_documents(
        question,
        retrieved_docs,
        top_k=5
    )

    # 4. Stop if reranking returns no documents.
    if not docs:
        return NO_MANUALS_ANSWER, [], ""

    # 5. Build context from reranked documents.
    context_parts = []

    for index, doc in enumerate(docs, start=1):
        source = doc.metadata.get("source", "unknown")
        page = doc.metadata.get("page_number", "unknown")

        context_parts.append(
            f"""
--- SOURCE {index} ---
Document: {source}
Page: {page}

{doc.page_content}
"""
        )

    context = "\n".join(context_parts)

    # 6. Build prompt and generate answer using local Qwen.
    prompt = build_prompt(context, question)
    answer = ask_llm(prompt)

    # Keep the retrieved context available internally,
    # even if Qwen returns the fallback answer.
    if answer.strip() == NO_MANUALS_ANSWER:
        return NO_MANUALS_ANSWER, docs, context

    return answer, docs, context


def ask_question(question, retriever):
    """
    Existing chatbot interface.

    Preserves the original return format:
        (answer, docs)

    Sources remain empty when the answer is unavailable.
    """

    answer, docs, context = _run_rag(question, retriever)

    if answer.strip() == NO_MANUALS_ANSWER:
        return NO_MANUALS_ANSWER, []

    return answer, docs


def ask_question_for_evaluation(question, retriever):
    """
    DeepEval interface.

    Returns:
        (answer, docs, context)

    Keeps retrieved context available even for fallback answers.
    """

    return _run_rag(question, retriever)
