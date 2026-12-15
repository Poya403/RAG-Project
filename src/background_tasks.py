from concurrent.futures import ThreadPoolExecutor
import logging
from src.memory.chat_memory import store_message

logger = logging.getLogger(__name__)
executor = ThreadPoolExecutor(max_workers=1)

def update_student_memory(db_chat_dir, conversation_id, question, question_type):
    try:
        # Extract and store student information in chatbot memory
        store_message(
            DATABASE_PATH=db_chat_dir,
            conversation_id=conversation_id,
            question_type=question_type,
            user_message=question
        )

        logger.info("Student memory updated successfully: %s", conversation_id)
        return True

    except Exception:
        logger.exception("Failed to update student memory: %s", conversation_id)
        return False


def submit_memory_update(db_chat_dir, conversation_id, question, question_type):
    if question_type == "REGULATION":
        return None

    return executor.submit(
        update_student_memory,
        db_chat_dir,
        conversation_id,
        question,
        question_type
    )