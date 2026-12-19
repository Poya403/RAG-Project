from sentence_transformers import CrossEncoder

# Load the reranker model once
reranker = CrossEncoder(
    "BAAI/bge-reranker-v2-m3",
    max_length=512,
    device="cpu"
)

def rerank(question, retrieved_chunks, top_k=2, min_score=None):
    if top_k < 1:
        raise ValueError("top_k must be greater than zero.")

    if not retrieved_chunks:
        return []

    # Create question and chunk pairs
    pairs = [
        (question, chunk["text"])
        for chunk in retrieved_chunks
    ]

    # Calculate relevance scores
    scores = reranker.predict(pairs)

    # Add scores to retrieved chunks
    for index, chunk in enumerate(retrieved_chunks):
        chunk["rerank_score"] = float(scores[index])

    # Sort chunks by relevance score
    ranked_chunks = sorted(
        retrieved_chunks,
        key=lambda chunk: chunk["rerank_score"],
        reverse=True
    )

    # Removing chunks with scores below the threshold
    if min_score is not None:
        ranked_chunks = [
            chunk for chunk in ranked_chunks
            if chunk["rerank_score"] >= min_score
        ]

    # Return the most relevant chunks
    return ranked_chunks[:top_k]
