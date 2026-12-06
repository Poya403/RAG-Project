
import json
from urllib.request import Request, urlopen
from urllib.error import HTTPError


def generate_answer(question, context, student_memory=None):
    student_memory = student_memory or {}

    if student_memory:
        memory_context = json.dumps(
            student_memory,
            ensure_ascii=False,
            indent=2
        )
    else:
        memory_context = "هیچ اطلاعاتی از دانشجو در حافظه ثبت نشده است."

    prompt = f"""
        تو یک دستیار آموزشی دانشگاه هستی.

        وظیفه تو پاسخ‌گویی به سؤالات دانشجویان بر اساس متن آیین‌نامه است.

        قوانین:

        1. پاسخ را فقط بر اساس متن ارائه‌شده تولید کن.
        2. هیچ اطلاعاتی را حدس نزن.
        3. مستقیماً به سؤال پاسخ بده.
        4. تمام شرایط و استثناهای مرتبط را در نظر بگیر.
        5. بین معدل، تعداد واحد، تعداد نیمسال و سایر کمیت‌ها تفاوت قائل شو.
        6. واحد اندازه‌گیری اعداد را تغییر نده.
        7. اگر سؤال درباره قوانین عمومی دانشگاه است، از اطلاعات شخصی دانشجو استفاده نکن.
        8. پاسخ را کوتاه، رسمی و دقیق بنویس.
        9. اگر در متن آیین‌نامه برای یک حکم، شرط، تبصره یا استثنا ذکر شده است،
        نباید آن را از پاسخ حذف کنی.
        10. اگر سؤال درباره حداکثر یا حداقل تعداد واحد، معدل یا محدودیت خاصی است،
        ابتدا قاعده عمومی و سپس استثناهای مرتبط با همان سؤال را بیان کن.
        11. اگر اجرای یک حکم مشروط به تأیید گروه آموزشی، موافقت دانشکده
        یا تحقق شرایط خاص دیگری است، حتماً آن شرط را در پاسخ ذکر کن.
        12. بین پاسخ کوتاه و پاسخ ناقص تفاوت قائل شو.
        پاسخ باید مختصر باشد، اما نباید شرایط ضروری و استثناهای مرتبط را حذف کند.

        متن آیین‌نامه:
        {context}

        سؤال:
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
