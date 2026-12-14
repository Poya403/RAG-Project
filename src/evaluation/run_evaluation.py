import json
from pathlib import Path

import requests

BASE_URL = "http://127.0.0.1:5000"
ASK_URL = f"{BASE_URL}/ask"

BASE_DIR = Path(__file__).resolve().parents[2]
EVALUATION_DIR = BASE_DIR / "data" / "evaluation"

REFERENCE_FILE = EVALUATION_DIR / "reference_answers.json"
RESULT_FILE = EVALUATION_DIR / "evaluation_results.json"

CONVERSATION_ID = 56

# Load reference questions
def load_questions():
    with open(REFERENCE_FILE, "r", encoding="utf-8") as file:
        questions = json.load(file)

    if len(questions) != 50:
        raise ValueError(
            f"Expected 50 questions, but found {len(questions)}"
        )

    return questions


# Send question and receive
# streaming response

def ask_chatbot(question):

    payload = {
        "question": question,
        "conversation_id": CONVERSATION_ID
    }

    full_answer = ""
    retrieved_sources = []

    try:
        with requests.post(
            ASK_URL,
            json=payload,
            stream=True,
            timeout=(10, 180)
        ) as response:

            response.raise_for_status()

            for line in response.iter_lines(decode_unicode=True):

                if not line:
                    continue

                event = json.loads(line)

                if event["type"] == "token":
                    full_answer += event["content"]

                elif event["type"] == "sources":
                    retrieved_sources = event["sources"]

        return {
            "answer": full_answer.strip(),
            "retrieved_sources": retrieved_sources,
            "error": None
        }

    except Exception as error:

        return {
            "answer": "",
            "retrieved_sources": [],
            "error": str(error)
        }

# Run evaluation
def run_evaluation():

    questions = load_questions()
    results = []

    print("------------------")
    print("Starting Chatbot Evaluation")
    print("------------------")

    for item in questions:

        question_id = item["id"]
        question = item["question"]

        print(f"\nQuestion {question_id}:")
        print(question)

        result = ask_chatbot(question)

        evaluation_item = {
            "id": question_id,
            "question": question,
            "expected_answer": item["expected_answer"],
            "key_points": item["key_points"],
            "source_articles": item["source_articles"],
            "actual_answer": result["answer"],
            "retrieved_sources": result["retrieved_sources"],
            "error": result["error"]
        }

        results.append(evaluation_item)

        if result["error"]:
            print("Error:", result["error"])
        else:
            print("Chatbot Answer:")
            print(result["answer"])

        print("------------------")

        # Save results after each question
        with open(RESULT_FILE, "w", encoding="utf-8") as file:
            json.dump(
                results,
                file,
                ensure_ascii=False,
                indent=4
            )

    print("\nEvaluation completed.")
    print(f"Results saved to: {RESULT_FILE}")


if __name__ == "__main__":
    run_evaluation()
