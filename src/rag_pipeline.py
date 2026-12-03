from src.retrieval import retrieve
from src.generation import generate_answer
from src.reranker import rerank

def answer_question(question, db_dir, top_k=5, rerank_top_k=2, student_memory=None):
    student_memory = student_memory or {}

    # Retrieve relevant chunks
    retrieved_chunks = retrieve(
        question=question,
        db_dir=db_dir,
        top_k=top_k
    )

    sources = []

    # Rerank retrieved chunks if available
    if retrieved_chunks:
        retrieved_chunks = rerank(
            question=question,
            retrieved_chunks=retrieved_chunks,
            top_k=rerank_top_k
        )

        sources = [
            chunk["text"] for chunk in retrieved_chunks
        ]

    # Send retrieved sources
    yield {
        "type": "sources",
        "sources": sources
    }

    # Combine retrieved texts into one context
    context = "\n\n".join(sources)

    # Generate the final answer using regulation and student memory
    for token in generate_answer(
        question,
        context,
        student_memory
    ):
        yield {
            "type": "token",
            "content": token
        }