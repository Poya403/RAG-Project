import json

from urllib.request import Request, urlopen
from urllib.error import HTTPError
from .utils.variables import model

def generate_answer(question, context, student_memory=None):
    student_memory = student_memory or {}

    # Convert student memory to JSON
    memory_context = json.dumps(
        student_memory,
        ensure_ascii=False,
        indent=2
    )

    if not student_memory:
        memory_context = "هیچ اطلاعاتی از دانشجو در حافظه ثبت نشده است."

    prompt = f"""
   تو یک دستیار آموزشی دانشگاه هستی که باید به سؤالات دانشجویان
   بر اساس دو منبع زیر پاسخ بدهی:

   1. آیین‌نامه: مرجع پاسخ به سؤالات مربوط به قوانین و مقررات دانشگاه.
   2. حافظه دانشجو: مرجع پاسخ به سؤالات شخصی و تحصیلی دانشجو.

   قوانین استفاده از منابع:

   1. برای سؤالات آیین‌نامه‌ای فقط از متن آیین‌نامه استفاده کن.
   2. برای سؤالات شخصی فقط از حافظه دانشجو استفاده کن.
   3. اگر سؤال به هر دو منبع نیاز دارد، از هر دو استفاده کن.
   4. اطلاعات دو منبع را با یکدیگر اشتباه نگیر.
   5. هیچ اطلاعاتی را حدس نزن یا از دانش عمومی خود جایگزین نکن.
   6. اگر اطلاعات موردنیاز در منبع مربوطه وجود ندارد، صریحاً اعلام کن.

   قوانین پاسخ‌گویی:

   1. مستقیماً، رسمی و دقیق به سؤال پاسخ بده.
   2. تمام شرایط، تبصره‌ها و استثناهای مرتبط را رعایت کن.
   3. ابتدا قاعده عمومی و سپس استثناهای مرتبط را بیان کن.
   4. تفاوت کمیت‌ها و واحدهای اندازه‌گیری را حفظ کن.
   5. پاسخ باید مختصر باشد، اما نباید ناقص یا فاقد شرایط ضروری باشد.

   حافظه دانشجو:
   {memory_context}

   متن آیین‌نامه:
   {context}

   سؤال دانشجو:
   {question}

   پاسخ:
   """

    data = {
        "model": model,
        "prompt": prompt,
        "stream": True,
        "keep_alive": "30m",
        "options": {
            "temperature": 0,
            "num_predict": 350,
            "num_ctx": 4096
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
    finally:
      print("------------------------------------------------")
      print("This prompt was sent to the chatbot: \n" + prompt)
      print("------------------------------------------------")