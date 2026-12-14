import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
EVALUATION_DIR = BASE_DIR / "data" / "evaluation"

SCORES_FILE = EVALUATION_DIR / "automatic_scores.json"
REPORT_FILE = EVALUATION_DIR / "metrics_report.json"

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


def calculate_metrics():
    if SCORES_FILE.exists():
        with open(SCORES_FILE, "r", encoding="utf-8") as file:
            scores = json.load(file)
    else:
        scores = []

    metrics = {}

    for criterion, title in CRITERIA.items():
        total_score = 0
        evaluated_count = 0

        for item in scores:
            if item.get("review_status") != "evaluated":
                continue

            criterion_data = item.get("criteria", {}).get(criterion)

            if not criterion_data:
                continue

            if not criterion_data["applicable"]:
                continue

            score = criterion_data.get("score")

            if not isinstance(score, int) or isinstance(score, bool) or not 0 <= score <= 5:
                raise ValueError(
                    f"Invalid score for question {item['id']}, "
                    f"criterion {criterion}"
                )

            total_score += score
            evaluated_count += 1

        percentage = None

        if evaluated_count > 0:
            percentage = round(
                (total_score / (evaluated_count * 5)) * 100,
                2
            )

        metrics[criterion] = {
            "title": title,
            "total_score": total_score,
            "evaluated_count": evaluated_count,
            "percentage": percentage
        }

    available_percentages = [
        item["percentage"]
        for item in metrics.values()
        if item["percentage"] is not None
    ]

    all_ten_evaluated = len(available_percentages) == 10

    report = {
        "criteria": metrics,
        "evaluated_criteria_count": len(available_percentages),
        "overall_valid": all_ten_evaluated,
        "overall_score": (
            round(sum(available_percentages) / 10, 2)
            if all_ten_evaluated else None
        ),
        "partial_average": (
            round(
                sum(available_percentages) /
                len(available_percentages), 2
            )
            if available_percentages else None
        )
    }

    with open(REPORT_FILE, "w", encoding="utf-8") as file:
        json.dump(report, file, ensure_ascii=False, indent=4)

    print("\nEvaluation Report")
    print("-----------------------------")

    for item in metrics.values():
        value = item["percentage"]

        if value is None:
            print(f"{item['title']}: Not evaluated")
        else:
            print(f"{item['title']}: {value}%")

    print("-----------------------------")

    if all_ten_evaluated:
        print(f"Overall Validity: {report['overall_score']}%")
    else:
        print("Overall Validity: Not calculated")
        print(f"Partial Average: {report['partial_average']}%")

    print(f"\nReport saved to: {REPORT_FILE}")


if __name__ == "__main__":
    calculate_metrics()
