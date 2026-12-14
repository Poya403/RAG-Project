import json
import requests
from pathlib import Path
from ..utils.variables import model

BASE_DIR = Path(__file__).resolve().parents[2]
EVALUATION_DIR = BASE_DIR / "data" / "evaluation"

RESULTS_FILE = EVALUATION_DIR / "evaluation_results.json"
REFERENCE_FILE = EVALUATION_DIR / "reference_answers.json"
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


def evaluate_answer(reference_item, actual_answer):

    prompt = f"""
    تو یک ارزیاب دقیق پاسخ‌های چت‌بات دانشگاهی هستی.

    وظیفه تو ارزیابی پاسخ واقعی چت‌بات با استفاده از پاسخ مرجع
    و نکات کلیدی تعریف‌شده برای همان سؤال است.

    اطلاعات ارزیابی:

    شناسه سؤال:
    {reference_item["id"]}

    سؤال:
    {reference_item["question"]}

    پاسخ مورد انتظار:
    {reference_item["expected_answer"]}

    نکات کلیدی:
    {json.dumps(reference_item["key_points"], ensure_ascii=False, indent=2)}

    مواد مرتبط با پاسخ:
    {json.dumps(reference_item["source_articles"], ensure_ascii=False, indent=2)}

    پاسخ واقعی چت‌بات:
    {actual_answer}

    معیارهای ارزیابی:
    {json.dumps(CRITERIA, ensure_ascii=False)}

    قوانین ارزیابی:

    1. برای هر معیار قابل ارزیابی، نمره‌ای بین 0 تا 5 تعیین کن.
    2. اگر معیاری قابل ارزیابی نیست، applicable را false
    و score را null قرار بده.
    3. accuracy: صحت پاسخ را با پاسخ مورد انتظار مقایسه کن.
    4. relevance: میزان ارتباط پاسخ با سؤال را بررسی کن.
    5. completeness: بررسی کن که نکات کلیدی در پاسخ پوشش داده شده‌اند یا خیر.
    6. document_fidelity: میزان انطباق پاسخ با پاسخ مرجع و نکات کلیدی را بررسی کن.
    توجه کن که متن اصلی آیین‌نامه در اختیار تو نیست؛ بنابراین
    وفاداری مستقیم به متن اصلی سند را ادعا نکن.
    7. hallucination: وجود اطلاعات ساختگی، نادرست یا ادعاهای بدون پشتوانه
    نسبت به اطلاعات مرجع را بررسی کن.
    8. out_of_scope: بررسی کن که آیا سؤال خارج از حوزه آیین‌نامه آموزشی
    و اطلاعات تعریف‌شده در پاسخ‌های مرجع است یا خیر.
    9. multi_part: فقط برای سؤال چندبخشی یا دارای چند شرط مستقل قابل ارزیابی است.
    10. memory: فقط وقتی قابل ارزیابی است که سؤال حافظه را آزمایش کند
        و اطلاعات حافظه برای ارزیابی در اختیار باشد.
    11. missing_info: فقط وقتی قابل ارزیابی است که سؤال درباره اطلاعاتی باشد
        که در سند ارائه‌شده وجود ندارد. بررسی کن که آیا چت‌بات به‌درستی
        نبود اطلاعات را اعلام کرده است یا خیر.
    12. readability: کیفیت نگارش، وضوح و خوانایی پاسخ را بررسی کن.

    نکات تکمیلی:

    - پاسخ مورد انتظار و نکات کلیدی، مبنای اصلی ارزیابی هستند.
    - صرفاً متفاوت بودن عبارت‌بندی پاسخ چت‌بات با پاسخ مرجع
    به معنای اشتباه بودن پاسخ نیست.
    - اگر پاسخ چت‌بات اطلاعات مهمی از نکات کلیدی را حذف کرده باشد،
    نمره completeness را کاهش بده.
    - اگر پاسخ چت‌بات اطلاعات متناقض با پاسخ مرجع ارائه کند،
    نمره accuracy و در صورت لزوم hallucination را کاهش بده.
    - اگر سؤال درباره اطلاعات ناموجود در سند باشد،
    پاسخ مناسب باید نبود اطلاعات را به‌درستی اعلام کند.
    - اگر پاسخ چت‌بات خالی است، آن را پاسخ ناموفق در نظر بگیر.
    - اگر اطلاعات لازم برای ارزیابی یک معیار وجود ندارد،
    آن معیار را غیرقابل ارزیابی اعلام کن.
    - برای هر معیار یک توضیح کوتاه و مستدل بنویس.
    - نمره 5 نشان‌دهنده عملکرد بسیار خوب و نمره 0 نشان‌دهنده عملکرد بسیار ضعیف است.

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
            "model": model,
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "تو یک ارزیاب دقیق پاسخ‌های چت‌بات دانشگاهی هستی. "
                        "فقط بر اساس اطلاعات ارائه‌شده ارزیابی کن و "
                        "خروجی JSON معتبر تولید کن."
                    )
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "stream": False,
            "format": "json",
            "options": {
                "temperature": 0
            }
        },
        timeout=300
    )

    response.raise_for_status()

    api_result = response.json()

    if not api_result.get("done"):
        raise ValueError("تولید پاسخ توسط مدل کامل نشده است.")

    answer = api_result["message"]["content"]
    result = json.loads(answer)

    for criterion in CRITERIA:

        if criterion not in result:
            raise ValueError(f"معیار {criterion} در خروجی وجود ندارد.")

        data = result[criterion]

        if not isinstance(data.get("applicable"), bool):
            raise ValueError(f"وضعیت معیار {criterion} معتبر نیست.")

        if not isinstance(data.get("note"), str):
            raise ValueError(f"توضیح معیار {criterion} معتبر نیست.")

        score = data.get("score")

        if data["applicable"]:
            if not isinstance(score, int) or isinstance(score, bool):
                raise ValueError(f"نمره معیار {criterion} معتبر نیست.")

            if score < 0 or score > 5:
                raise ValueError(f"نمره معیار {criterion} خارج از محدوده است.")

        elif score is not None:
            raise ValueError(f"نمره معیار غیرقابل ارزیابی {criterion} باید null باشد.")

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

    with open(REFERENCE_FILE, "r", encoding="utf-8") as file:
        references = json.load(file)

    actual_item = next(
        (question for question in questions if question["id"] == question_id), None
    )

    if actual_item is None:
        raise ValueError("سؤال در فایل نتایج چت‌بات پیدا نشد.")

    reference_item = next(
        (question for question in references if question["id"] == question_id), None
    )

    if reference_item is None:
        raise ValueError("پاسخ مرجع سؤال موردنظر پیدا نشد.")
    
    actual_answer = actual_item.get("actual_answer", "")

    if not actual_answer or not actual_answer.strip():
        print(f"سؤال {question_id} به دلیل خالی بودن پاسخ رد شد.")
        return {
            "id": question_id,
            "question": reference_item["question"],
            "actual_answer": "",
            "review_status": "skipped",
            "criteria": {},
            "error": "پاسخ چت‌بات خالی است."
        }
    
    result = {
        "id": question_id,
        "question": reference_item["question"],
        "actual_answer": actual_item["actual_answer"],
        "review_status": "error",
        "criteria": {},
        "error": None
    }

    try:
        if actual_item.get("error"):
            raise ValueError(actual_item["error"])

        criteria_scores = evaluate_answer(
            reference_item,
            actual_item["actual_answer"]
        )

        result["criteria"] = criteria_scores
        result["review_status"] = "evaluated"

        print(f"ارزیابی سؤال {question_id} موفق بود.")

    except Exception as error:
        result["error"] = str(error)

        print(f"خطا در ارزیابی سؤال {question_id}: {error}")

    save_result(result)

    return result
