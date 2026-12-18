from backend.db.database import SessionLocal
from backend.models.document import Document

from rag_engine.embedding import get_embedding
from rag_engine.retriever import get_retriever
from rag_engine.pipeline import ask_question_for_evaluation

from vector_db.qdrant import get_qdrant

from deepeval.models import OllamaModel
from deepeval.metrics import (
    FaithfulnessMetric,
    AnswerRelevancyMetric,
)
from deepeval.test_case import LLMTestCase


def main():
    db = SessionLocal()
    client = None

    try:
        # 1. Get approved and active document IDs
        approved_document_ids = [
            row[0]
            for row in db.query(Document.id).filter(
                Document.status == "APPROVED",
                Document.active.is_(True)
            ).all()
        ]

        if not approved_document_ids:
            raise RuntimeError("No approved active documents found.")

        print("Approved document IDs:", approved_document_ids)

        # 2. Load the embedding model
        embeddings = get_embedding()
        print("\nBGE embedding model loaded.")

        # 3. Connect to Qdrant
        client = get_qdrant()

        # 4. Create the approved-document retriever
        retriever = get_retriever(
            client,
            embeddings,
            approved_document_ids
        )

        # 5. Run the OTS RAG pipeline
        question = (
            "According to our implementation plan, "
            "which two DeepEval metrics should we implement first?"
        )

        print("\nRunning OTS RAG pipeline...")

        answer, docs, context = ask_question_for_evaluation(
            question,
            retriever
        )

        print("\n========== RAG OUTPUT ==========")
        print("\nQuestion:", question)
        print("\nGenerated answer:")
        print(answer)

        # 6. Prepare and inspect the retrieved context
        retrieval_context = [
            doc.page_content
            for doc in docs
        ]

        print("\n========== RETRIEVED CONTEXT ==========")

        for index, doc in enumerate(docs, start=1):
            print(f"\n--- Retrieved Chunk {index} ---")
            print("Metadata:", doc.metadata)
            print("Content:")
            print(doc.page_content)

        print("\n========== END RETRIEVED CONTEXT ==========")

        # 7. Prepare the DeepEval test case
        test_case = LLMTestCase(
            input=question,
            actual_output=answer,
            retrieval_context=retrieval_context,
        )

        # 8. Configure the local Llama 3.2 evaluation judge
        judge = OllamaModel(
            model="llama3.2:latest",
            base_url="http://host.docker.internal:11434",
            temperature=0,
        )

        # 9. Configure Faithfulness metric
        faithfulness = FaithfulnessMetric(
            threshold=0.7,
            model=judge,
            include_reason=True,
            verbose_mode=True,
        )

        # 10. Configure Answer Relevancy metric
        answer_relevancy = AnswerRelevancyMetric(
            threshold=0.7,
            model=judge,
            include_reason=True,
            verbose_mode=True,
        )

        # 11. Run Faithfulness evaluation
        print("\n========== FAITHFULNESS ==========")

        faithfulness.measure(test_case)

        print("\nFaithfulness Score:", faithfulness.score)
        print("Threshold:", faithfulness.threshold)
        print("Passed:", faithfulness.is_successful())
        print("Reason:", faithfulness.reason)

        # 12. Run Answer Relevancy evaluation
        print("\n========== ANSWER RELEVANCY ==========")

        answer_relevancy.measure(test_case)

        print("\nAnswer Relevancy Score:", answer_relevancy.score)
        print("Threshold:", answer_relevancy.threshold)
        print("Passed:", answer_relevancy.is_successful())
        print("Reason:", answer_relevancy.reason)

        print("\n========== EVALUATION COMPLETED ==========")

    finally:
        db.close()

        if client is not None:
            client.close()


if __name__ == "__main__":
    main()
