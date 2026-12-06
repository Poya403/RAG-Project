import json
from src.rag_pipeline import answer_question
from src.chat_database import save_message
from ..chat_memory import get_student_memory

def generate_answer(question, db_vector_dir, db_chat_dir, conversation_id):
    # Retrieve student memory
    # student_memory = get_student_memory(
    #     db_chat_dir,
    #     conversation_id
    # )

    student_memory = {}

    answer_generator = answer_question(
        question=question,
        db_dir=db_vector_dir,
        top_k=5,
        student_memory=student_memory
    )

    full_answer = ""
    retrieved_sources = []

    for event in answer_generator:
         # Collect answer tokens
        if event["type"] == "token":
            full_answer += event["content"]

        # Collect retrieved sources
        elif event["type"] == "sources":
            retrieved_sources = event["sources"]

        # Convert event to JSON
        json_data = json.dumps(
            event,
            ensure_ascii=False
        )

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