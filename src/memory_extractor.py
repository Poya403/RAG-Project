import json
from urllib.request import Request, urlopen
from urllib.error import HTTPError

def extract_student_info(messages):
    student_messages = [
        message["content"]
        for message in messages
        if message["role"] == "user"
    ]

    prompt = f"""
    تو یک سیستم استخراج اطلاعات از مکالمات دانشجو هستی.
    وظیفه تو استخراج اطلاعات شخصی و تحصیلی دانشجو از پیام‌های او و تبدیل آن‌ها به یک ساختار JSON مشخص است.

    قوانین استخراج:

    1. فقط اطلاعاتی را استخراج کن که خود دانشجو به‌صورت صریح بیان کرده است.
    2. از حدس زدن، استنباط شخصی یا تکمیل اطلاعات ناقص خودداری کن.
    3. اطلاعاتی که دستیار بیان کرده است، حتی اگر درست به نظر برسند، منبع معتبر محسوب نمی‌شوند؛ مگر اینکه دانشجو آن‌ها را تأیید کرده باشد.
    4. اگر دانشجو اطلاعات قبلی خود را اصلاح کرد، آخرین اطلاعات تأییدشده را در نظر بگیر.
    5. اطلاعات تکراری را حذف کن.
    6. فقط اطلاعات نسبتاً پایدار و مفید برای شخصی‌سازی پاسخ‌های آینده را استخراج کن.
    7. سؤالات عمومی، درخواست‌های موقت و موضوعاتی که صرفاً درباره آن‌ها سؤال شده است، نباید به‌عنوان اطلاعات شخصی دانشجو ثبت شوند.

    قوانین مهم برای دسته‌بندی اطلاعات:

    - major: رشته تحصیلی دانشجو.
    - degree: مقطع تحصیلی دانشجو.
    - university_name: نام دانشگاه محل تحصیل دانشجو.
    - current_semester: شماره ترم فعلی دانشجو. این مقدار حتماً باید عدد صحیح باشد، نه متن.
    - interests: موضوعات و حوزه‌هایی که دانشجو صریحاً به آن‌ها علاقه نشان داده است.
    - skills: مهارت‌ها و توانایی‌هایی که دانشجو صریحاً گفته در آن‌ها دانش یا تجربه دارد.
    - goal: اهداف تحصیلی یا شغلی بلندمدت دانشجو.
    - entry_year: عبارت‌های «ورودی»، «سال ورود» و «ورودی دانشگاه» همیشه به entry_year مربوط هستند
   
     تفاوت interests و skills را با دقت رعایت کن:

    - علاقه داشتن به یک موضوع به معنی داشتن مهارت در آن نیست.
    - بلد بودن یک موضوع به معنی علاقه داشتن به آن نیست.
    - اگر دانشجو بگوید «به پایتون علاقه دارم»، پایتون باید در interests قرار بگیرد، نه skills.
    - اگر دانشجو بگوید «با یادگیری ماشین کمی آشنا هستم»، یادگیری ماشین باید در skills با توضیح سطح مقدماتی ثبت شود.
    - اگر دانشجو صریحاً بگوید هم به موضوعی علاقه دارد و هم در آن مهارت دارد، می‌توان آن را در هر دو فهرست قرار داد.
    - سطح مهارت را فقط در صورتی مشخص کن که دانشجو درباره آن اطلاعات داده باشد.
    - از تبدیل علاقه‌مندی‌ها به مهارت یا تبدیل مهارت‌ها به علاقه‌مندی خودداری کن.

    ساختار خروجی باید دقیقاً شامل کلیدهای زیر باشد:

    قالب جیسون:
        major: null,
        degree: null,
        university_name: null,
        current_semester: null,
        interests: [],
        skills: [],
        goal: null
    

    قوانین خروجی:

    1. هیچ کلیدی را حذف یا اضافه نکن.
    2. اگر اطلاعات یک فیلد مشخص نیست، برای فیلدهای متنی مقدار null قرار بده.
    3. اگر اطلاعات مربوط به interests یا skills مشخص نیست، آرایه خالی قرار بده.
    4. مقدار current_semester باید عدد صحیح یا null باشد.
    5. تمام مقادیر متنی را به زبان فارسی بنویس.
    6. خروجی باید JSON معتبر باشد.
    7. هیچ توضیح، مقدمه، نتیجه‌گیری یا Markdown خارج از JSON تولید نکن.

    پیام‌های دانشجو:

    {student_messages}

    خروجی JSON:
    """

    data = {
        "model": "gemma3:4b",
        "prompt": prompt,
        "stream": False,
        "format": "json",
        "keep_alive": "10m",
        "options": {
            "temperature": 0,
            "num_predict": 300,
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
            result = json.loads(response.read().decode("utf-8"))

            summary_information = json.loads(result["response"])

            return summary_information

    except HTTPError as error:
        print("Ollama API Error:")
        print(error.read().decode("utf-8"))
        raise

    except (json.JSONDecodeError, KeyError) as error:
        print("Invalid Ollama response:", error)
        raise

