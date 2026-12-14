import json
from src.rag.rag_pipeline import answer_question
from src.chat_database import save_message
from ..memory.chat_memory import get_student_memory

def generate_answer(question, db_vector_dir, db_chat_dir, conversation_id, question_type="REGULATION"):
    # Retrieve student memory
    if question_type == "REGULATION":
        student_memory = None
    else: 
        student_memory = get_student_memory(db_chat_dir, conversation_id)

    answer_generator = answer_question(
        question=question,
        db_dir=db_vector_dir,
        top_k=5,
        student_memory=student_memory,
        question_type=question_type
    )

    full_answer = ""
    retrieved_sources = []

    for event in answer_generator:
        if event["type"] == "token":
            # Collect answer tokens
            full_answer += event["content"]

        elif event["type"] == "sources":
            if question_type in ("REGULATION", "HYBRID"):
                # Collect retrieved sources
                retrieved_sources = event["sources"]
            else:
                continue

        # Convert event to JSON
        json_data = json.dumps(event, ensure_ascii=False)

        yield json_data + "\n"

     # Save complete assistant answer
    if full_answer.strip():
        save_message(
            db_chat_dir,
            conversation_id,
            "assistant",
            full_answer,
            retrieved_sources
        )