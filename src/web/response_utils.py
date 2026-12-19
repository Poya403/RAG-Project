import json
from src.rag.rag_pipeline import answer_question
from src.chat_database import save_message
from ..memory.chat_memory import get_student_memory
from src.background_tasks import submit_memory_update

def generate_answer(question, db_vector_dir, db_chat_dir, conversation_id, question_type="REGULATION"):
    # Retrieve student memory
    if question_type == "REGULATION":
        student_memory = None
    else: 
        student_memory = get_student_memory(db_chat_dir, conversation_id)

    answer_generator = answer_question(
        question=question,
        db_dir=db_vector_dir,
        top_k=10,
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

    if full_answer.strip():
        # Save complete assistant answer
        save_message(
            db_chat_dir,
            conversation_id,
            "assistant",
            full_answer,
            retrieved_sources
        )

    # Determine memory extraction status
    if question_type == "REGULATION":
        memory_status = "skipped"
    elif full_answer.strip():
        memory_future = submit_memory_update(
            db_chat_dir,
            conversation_id,
            question,
            question_type
        )

        if memory_future is not None:
            memory_success = memory_future.result()
            memory_status = "done" if memory_success else "undone"
        else:
            memory_status = "undone"
    else:
        memory_status = "undone"

    # Notify frontend
    yield json.dumps({
        "type": "request_complete",
        "question_type": question_type,
        "memory_extraction": memory_status
    }, ensure_ascii=False) + "\n"