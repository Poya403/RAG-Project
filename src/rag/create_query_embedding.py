from sentence_transformers import SentenceTransformer

model = SentenceTransformer("intfloat/multilingual-e5-base")

def create_query_embedding(question):
    # Prevent excessively long input
    if len(question) > 2000:
        raise ValueError("The question is too long.")
    
    query = "query: " + question

    # Check the token limit
    tokens = model.tokenizer(query, truncation=False)["input_ids"]

    if len(tokens) > model.max_seq_length:
        raise ValueError("The query exceeds the token limit.")

    # Convert the query into an embedding
    embedding = model.encode(
        query,
        normalize_embeddings=True
    )

    return embedding.tolist()