from src.rag.retrieval import retrieve
from src.generation import generate_answer
from src.rag.reranker import rerank

def answer_question(question, db_dir, top_k=10, rerank_top_k=2, student_memory=None, question_type="REGULATION"):
    student_memory = student_memory or {}
    sources = []
    context = ""

    # Retrieve regulations only for regulation and hybrid questions
    if question_type in ("REGULATION", "HYBRID"):
        # Retrieve relevant chunks
        retrieved_chunks = retrieve(
            question=question,
            db_dir=db_dir,
            top_k=top_k
        )

        # Rerank retrieved chunks if available
        if retrieved_chunks:
            retrieved_chunks = rerank(
                question=question,
                retrieved_chunks=retrieved_chunks,
                top_k=rerank_top_k,
                min_score=None
            )

            sources = [chunk["text"] for chunk in retrieved_chunks]

        # Combine retrieved texts into one context
        context = "\n\n".join(sources)
        
        # Send retrieved sources
        yield { "type": "sources", "sources": sources }

    # Generate the final answer using regulation and student memory
    for token in generate_answer(question, context, student_memory, question_type):
        yield { "type": "token", "content": token }