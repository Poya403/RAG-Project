import json
from src.rag.rag_pipeline import answer_question
from pathlib import Path

def generate_evaluation_answer(question, db_vector_dir, evaluation_id, results_path):
    answer_parts = []
    retrieved_sources = []

    answer_generator = answer_question(
        question=question,
        db_dir=db_vector_dir,
        top_k=5,
        student_memory=None
    )
    
    for event in answer_generator:
        if event["type"] == "token":
            answer_parts.append(event["content"])

        if event["type"] == "sources":
            retrieved_sources = event["sources"]

        yield json.dumps(event, ensure_ascii=False) + "\n"

    # Combine all generated tokens
    actual_answer = "".join(answer_parts)

    results_path = Path(results_path)
    
    with open(results_path, "r", encoding="utf-8") as file:
        results = json.load(file)

    for item in results:
        if item["id"] == evaluation_id:
            item["actual_answer"] = actual_answer
            item["retrieved_sources"] = retrieved_sources
            item["error"] = None
            break
    else:
        raise ValueError(f"Evaluation question {evaluation_id} not found.")

    # Save updated results
    temp_path = results_path.with_suffix(".tmp")

    with open(temp_path, "w", encoding="utf-8") as file:
        json.dump(results, file, ensure_ascii=False, indent=4)

    temp_path.replace(results_path)