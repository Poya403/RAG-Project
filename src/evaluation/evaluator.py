from src.chat_database import get_conversation
from pathlib import Path
import json
import re
from src.evaluation.similarity import add_semantic_similarity

BASE_DIR = Path(__file__).resolve().parent.parent.parent
REFERENCE_ANSWERS_PATH = BASE_DIR / "data" / "evaluation" / "reference_answers.json"
DATABASE_PATH = BASE_DIR / "data" / "chat_history.db"

def load_reference_answers():
    with open(REFERENCE_ANSWERS_PATH, "r", encoding="utf-8") as file:
        return json.load(file)

def normalize_text(text):
    text = text.strip()

    # یکسان‌سازی حروف عربی و فارسی
    text = text.replace("ي", "ی")
    text = text.replace("ك", "ک")

    # حذف نیم‌فاصله و فاصله‌های اضافی
    text = text.replace("\u200c", " ")
    # حذف علائم نگارشی
    text = re.sub(r"[^\w\s]", "", text)
    # یکسان‌سازی فاصله‌ها
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def find_reference_answer(question, reference_answers):
    normalized_question = normalize_text(question)

    for reference in reference_answers:
        if normalize_text(reference["question"]) == normalized_question:
            return reference

    return None

def evaluator(DATABASE_PATH, conversation_id):
    conversation = get_conversation(DATABASE_PATH, conversation_id)

    if conversation is None:
        return {"success": False, "error": "conversation_not_found"}

    messages = conversation["messages"]

    reference_answers = load_reference_answers()

    pairs = []
    current_question = None

    for message in messages:
        if message["role"] == "user":
            current_question = message["content"]

        elif message["role"] == "assistant" and current_question is not None:
            reference = find_reference_answer(
                current_question,
                reference_answers
            )

            pairs.append({
                "question": current_question,
                "answer": message["content"],
                "sources": message.get("sources", []),
                "reference": reference,
                "reference_status": ("matched" if reference else "not_found")
            })

            current_question = None

    pairs = add_semantic_similarity(pairs)

    matched_count = sum(
        1 for pair in pairs
        if pair["reference_status"] == "matched"
    )

    return {
        "success": True,
        "total_pairs": len(pairs),
        "matched_references": matched_count,
        "unmatched_references": len(pairs) - matched_count,
        "pairs": pairs
    }

if __name__ == "__main__":
    result = evaluator(DATABASE_PATH, 20)
    print(json.dumps(result, ensure_ascii=False, indent=4))