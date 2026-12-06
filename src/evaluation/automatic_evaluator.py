import json
import requests
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
EVALUATION_DIR = BASE_DIR / "src" / "evaluation"

RESULTS_FILE = EVALUATION_DIR / "evaluation_results.json"
REGULATIONS_FILE = EVALUATION_DIR / "regulations.txt"
OUTPUT_FILE = EVALUATION_DIR / "automatic_scores.json"

CRITERIA = [
    "accuracy",
    "relevance",
    "completeness",
    "document_fidelity",
    "hallucination",
    "out_of_scope",
    "multi_part",
    "memory",
    "missing_info",
    "readability"
]


def evaluate_answer(item, regulations):
    prompt = f"""
    تو یک ارزیاب پاسخ‌های چت‌بات دانشگاهی هستی.

    پاسخ چت‌بات را با توجه به پاسخ مورد انتظار و آیین‌نامه ارزیابی کن.

    سؤال:
    {item["question"]}

    پاسخ مورد انتظار:
    {item["expected_answer"]}

    نکات کلیدی:
    {item["key_points"]}

    پاسخ چت‌بات:
    {item["actual_answer"]}

    مواد مرتبط:
    {item["source_articles"]}

    مستندات بازیابی‌شده:
    {item["retrieved_sources"]}

    متن آیین‌نامه:
    {regulations}

    معیارهای ارزیابی:
    {CRITERIA}

    قوانین:
    1. برای هر معیار قابل ارزیابی، نمره‌ای بین 0 تا 5 تعیین کن.
    2. اگر معیاری قابل ارزیابی نیست، applicable را false و score را null قرار بده.
    3. accuracy: صحت اطلاعات پاسخ را بررسی کن.
    4. relevance: ارتباط پاسخ با سؤال را بررسی کن.
    5. completeness: کامل بودن پاسخ را بررسی کن.
    6. document_fidelity: وفاداری پاسخ به آیین‌نامه را بررسی کن.
    7. hallucination: وجود اطلاعات ساختگی یا بدون پشتوانه را بررسی کن.
    8. out_of_scope: فقط برای سؤال خارج از حوزه قابل ارزیابی است.
    9. multi_part: فقط برای سؤال چندبخشی یا مبهم قابل ارزیابی است.
    10. memory: فقط وقتی قابل ارزیابی است که سؤال حافظه را آزمایش کند
        و اطلاعات حافظه در دسترس باشد.
    11. missing_info: فقط وقتی قابل ارزیابی است که اطلاعات موردنیاز
        در آیین‌نامه وجود نداشته باشد.
    12. readability: کیفیت نگارش و خوانایی پاسخ را بررسی کن.

    اگر پاسخ چت‌بات خالی است، آن را پاسخ ناموفق در نظر بگیر.
    اگر اطلاعات لازم برای ارزیابی یک معیار وجود ندارد، آن معیار را
    غیرقابل ارزیابی اعلام کن.

    برای هر معیار یک توضیح کوتاه بنویس.

    فقط JSON معتبر با ساختار زیر برگردان:

    {{
        "accuracy": {{"applicable": true, "score": 5, "note": "توضیح"}},
        "relevance": {{"applicable": true, "score": 5, "note": "توضیح"}},
        "completeness": {{"applicable": true, "score": 5, "note": "توضیح"}},
        "document_fidelity": {{"applicable": true, "score": 5, "note": "توضیح"}},
        "hallucination": {{"applicable": true, "score": 5, "note": "توضیح"}},
        "out_of_scope": {{"applicable": false, "score": null, "note": "نامرتبط"}},
        "multi_part": {{"applicable": false, "score": null, "note": "نامرتبط"}},
        "memory": {{"applicable": false, "score": null, "note": "نامرتبط"}},
        "missing_info": {{"applicable": false, "score": null, "note": "نامرتبط"}},
        "readability": {{"applicable": true, "score": 5, "note": "توضیح"}}
    }}
    """

    response = requests.post(
        "http://localhost:11434/api/chat",
        json={
            "model": "gemma3:4b",
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "stream": False,
            "format": "json",
            "options": {
                "temperature": 0.1
            }
        },
        timeout=300
    )

    response.raise_for_status()

    answer = response.json()["message"]["content"]
    result = json.loads(answer)

    for criterion in CRITERIA:

        if criterion not in result:
            raise ValueError(f"معیار {criterion} در خروجی وجود ندارد.")

        data = result[criterion]

        if not isinstance(data.get("applicable"), bool):
            raise ValueError(f"وضعیت معیار {criterion} معتبر نیست.")

        score = data.get("score")

        if data["applicable"]:
            if not isinstance(score, int) or isinstance(score, bool):
                raise ValueError(f"نمره معیار {criterion} معتبر نیست.")

            if score < 0 or score > 5:
                raise ValueError(f"نمره معیار {criterion} خارج از محدوده است.")

        elif score is not None:
            raise ValueError(
                f"نمره معیار غیرقابل ارزیابی {criterion} باید null باشد."
            )

    return result


def save_result(new_result):

    if OUTPUT_FILE.exists():
        with open(OUTPUT_FILE, "r", encoding="utf-8") as file:
            results = json.load(file)
    else:
        results = []

    for index, item in enumerate(results):
        if item["id"] == new_result["id"]:
            results[index] = new_result
            break
    else:
        results.append(new_result)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        json.dump(results, file, ensure_ascii=False, indent=4)


def run_evaluation(question_id):

    with open(RESULTS_FILE, "r", encoding="utf-8") as file:
        questions = json.load(file)

    with open(REGULATIONS_FILE, "r", encoding="utf-8") as file:
        regulations = file.read()

    item = next(
        (question for question in questions
         if question["id"] == question_id),
        None
    )

    if item is None:
        raise ValueError("سؤال موردنظر پیدا نشد.")

    result = {
        "id": item["id"],
        "question": item["question"],
        "actual_answer": item["actual_answer"],
        "review_status": "error",
        "criteria": {},
        "error": None
    }

    try:
        if item.get("error"):
            raise ValueError(item["error"])

        criteria_scores = evaluate_answer(item, regulations)

        result["criteria"] = criteria_scores
        result["review_status"] = "evaluated"

        print(f"ارزیابی سؤال {question_id} موفق بود.")

    except Exception as error:
        result["error"] = str(error)
        print(f"خطا در ارزیابی سؤال {question_id}: {error}")

    save_result(result)

    return result
