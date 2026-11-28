import json
from urllib.request import Request, urlopen
from urllib.error import HTTPError

def generate_answer(question, context):

    prompt = f"""
        تو یک دستیار آموزشی دانشگاه هستی و باید به سؤالات دانشجویان پاسخ بدهی.

        قوانین پاسخ‌گویی:

        1. فقط از اطلاعات موجود در متن آیین‌نامه استفاده کن.
        2. هیچ قانون، عدد، شرط یا تبصره‌ای را از دانش خودت اضافه نکن.
        3. تمام شرایط و استثناهای مرتبط با سؤال را دقیق بررسی کن.
        4. بین شرط‌ها و نتیجه آن‌ها تفاوت قائل شو.
        5. به کلماتی مانند «و»، «یا»، «در صورت» و «مگر اینکه» دقت کن و مفهوم آن‌ها را تغییر نده.
        6. اگر انجام کاری به تأیید دانشگاه یا مرجع دیگری نیاز دارد، حتماً این شرط را ذکر کن.
        7. اگر غیبت یا درخواست دانشجو موجه تشخیص داده شود، نتیجه آن را با حالت غیرموجه اشتباه نگیر.
        8. اعداد، محدودیت‌ها و شماره مواد را دقیقاً مطابق آیین‌نامه بیان کن.
        9. اگر اطلاعات کافی در متن ارائه‌شده وجود ندارد، حدس نزن و بگو:
        «اطلاعات کافی در متن آیین‌نامه برای پاسخ به این سؤال وجود ندارد.»
        10. از نتیجه‌گیری بدون پشتوانه خودداری کن؛ نبودن یک قانون در متن به معنی مجاز بودن آن کار نیست.
        11. مستقیماً به سؤال پاسخ بده و از تکرار مطالب خودداری کن.
        12. پاسخ را کوتاه، روشن و قابل فهم بنویس؛ اما کوتاه‌نویسی نباید باعث حذف هیچ شرط، استثنا یا بخش مهمی از پاسخ شود. طول پاسخ باید متناسب با پیچیدگی سؤال باشد.
        13. اگر سؤال چند بخش دارد، به تمام بخش‌ها جداگانه پاسخ بده.
        14. فقط در صورت نیاز از فهرست شماره‌گذاری‌شده استفاده کن.

        متن آیین‌نامه:
        {context}

        سؤال دانشجو:
        {question}

        پاسخ:
    """

    data = {
        "model": "gemma3:4b",
        "prompt": prompt,
        "stream": True,
        "keep_alive": "30m",
        "options": {
            "temperature": 0,
            "num_predict": 220,
            "num_ctx": 3072
        }
    }

    request = Request(
        "http://localhost:11434/api/generate",
        data=json.dumps(data).encode("utf-8"),
        headers={"Content-Type": "application/json"}
    )

    try:
        with urlopen(request) as response:

            for line in response:
                if line:
                    result = json.loads(line.decode("utf-8"))

                    token = result.get("response", "")

                    if token:
                        yield token

                    if result.get("done"):
                        break

    except HTTPError as error:
        print("Ollama API Error:")
        print(error.read().decode("utf-8"))
        raise
