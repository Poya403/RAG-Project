from sentence_transformers import SentenceTransformer
import numpy as np

_model = None

def get_model():
    global _model

    if _model is None:
        _model = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")

    return _model

def add_semantic_similarity(pairs):
    evaluated_pairs = [pair.copy() for pair in pairs]
    valid_pairs = []

    for pair in evaluated_pairs:
        if pair.get("reference_status") == "matched":
            if pair.get("reference") is not None:
                answer = pair.get("answer", "").strip()
                expected_answer = pair["reference"].get("expected_answer", "").strip()

                if answer and expected_answer:
                    valid_pairs.append(pair)

    if len(valid_pairs) == 0:
        for pair in evaluated_pairs:
            pair["semantic_similarity"] = None
            pair["similarity_status"] = "not_applicable"

        return evaluated_pairs

    model = get_model()

    scores = []

    for pair in valid_pairs:
        answer = pair["answer"]
        expected_answer = pair["reference"]["expected_answer"]

        texts = [answer, expected_answer]

        embeddings = model.encode(texts, normalize_embeddings=True)

        answer_vector = embeddings[0]
        expected_vector = embeddings[1]

        similarity = np.dot(answer_vector, expected_vector)

        scores.append(round(float(similarity), 4))

    score_index = 0

    for pair in evaluated_pairs:
        if pair in valid_pairs:
            pair["semantic_similarity"] = scores[score_index]
            pair["similarity_status"] = "calculated"
            score_index += 1
        else:
            pair["semantic_similarity"] = None
            pair["similarity_status"] = "not_applicable"

    return evaluated_pairs
