
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

RESULTS_FILE = BASE_DIR / "evaluation_results.json"
OUTPUT_FILE = BASE_DIR / "manual_scores.json"

CRITERIA = {
    "accuracy": "صحت پاسخ",
    "relevance": "ارتباط پاسخ با سؤال",
    "completeness": "کامل بودن پاسخ",
    "document_fidelity": "وفاداری به مستندات",
    "hallucination": "مقابله با توهم",
    "out_of_scope": "مدیریت سؤالات خارج از حوزه",
    "multi_part": "درک سؤالات چندبخشی و مبهم",
    "memory": "عملکرد حافظه",
    "missing_info": "مدیریت اطلاعات ناموجود",
    "readability": "کیفیت نگارش و خوانایی"
}


def load_results():
    if not RESULTS_FILE.exists():
        raise FileNotFoundError(
            f"Evaluation results not found: {RESULTS_FILE}"
        )

    with open(RESULTS_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def create_score_template(results):
    manual_scores = []

    for item in results:
        criteria_scores = {}

        for criterion in CRITERIA:
            criteria_scores[criterion] = {
                "applicable": None,
                "score": None,
                "note": ""
            }

        record = {
            "id": item["id"],
            "question": item["question"],
            "actual_answer": item.get("actual_answer", ""),
            "review_status": "pending",
            "criteria": criteria_scores
        }

        manual_scores.append(record)

    return manual_scores


def main():
    results = load_results()

    if not isinstance(results, list):
        raise ValueError("Evaluation results must be a JSON list.")

    ids = [item["id"] for item in results]

    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate question IDs found!")

    manual_scores = create_score_template(results)

    if OUTPUT_FILE.exists():
        print("manual_scores.json already exists.")
        print("To avoid overwriting previous scores, execution stopped.")
        return

    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        json.dump(
            manual_scores,
            file,
            ensure_ascii=False,
            indent=4
        )

    empty_answers = sum(
        1 for item in results
        if not item.get("actual_answer", "").strip()
    )

    print("------------------------------")
    print("Manual Score Template Created")
    print("------------------------------")
    print(f"Total records: {len(manual_scores)}")
    print(f"Empty answers: {empty_answers}")
    print(f"Criteria per question: {len(CRITERIA)}")
    print(f"Output: {OUTPUT_FILE}")
    print("------------------------------")


if __name__ == "__main__":
    main()
