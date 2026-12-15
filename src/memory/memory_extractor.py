import json
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from ..utils.variables import model

def extract_student_info(user_message):
   if not user_message or not user_message.strip():
        return None

   prompt = """
    تو یک استخراج‌کننده اطلاعات دانشجو هستی.

    وظیفه تو استخراج اطلاعات شخصی و تحصیلی دانشجو از پیام جدید او است.

    فقط اطلاعاتی را استخراج کن که دانشجو صریحاً در پیام خود بیان کرده است.
    هیچ اطلاعاتی را حدس نزن و از دانش عمومی خود استفاده نکن.

    اطلاعات را در سه بخش زیر دسته‌بندی کن:

    1. profile:
       - first_name
       - last_name
       - major
       - degree
       - university_name
       - entry_year
       - interests
       - skills
       - goal

    2. academic_state:
       - current_semester
       - overall_gpa
       - academic_year
       - academic_status

    3. student_grades:
       - course_name
       - course_grade
       - credits
       - semester
       - academic_year

    قوانین:

    1. فقط اطلاعات موجود در پیام جدید را استخراج کن.
    2. اطلاعاتی را که دانشجو بیان نکرده است، null قرار بده.
    3. برای interests و skills از آرایه استفاده کن.
    4. اگر اطلاعات جدیدی برای یک بخش وجود ندارد، آن بخش را خالی برگردان.
    5. اگر دانشجو درباره نمره یک درس صحبت نکرده است، هیچ سابقه درسی ایجاد نکن.
    6. بین معدل کل و نمره یک درس تفاوت قائل شو.
    7. بین ترم تحصیلی و سال تحصیلی تفاوت قائل شو.
    8. اگر دانشجو اطلاعات قبلی خود را اصلاح می‌کند، مقدار جدید را استخراج کن.
    9. از اطلاعات قبلی یا پیام‌های دیگر استفاده نکن.

    خروجی باید دقیقاً JSON معتبر و با ساختار زیر باشد:

    {
      "profile": {
         "first_name": null,
         "last_name": null,
         "major": null,
         "degree": null,
         "university_name": null,
         "entry_year": null,
         "interests": [],
         "skills": [],
         "goal": null
      },
      "academic_state": {
         "current_semester": null,
         "overall_gpa": null,
         "academic_year": null,
         "academic_status": null
      },
      "student_grades": []
    }

    پیام جدید دانشجو:
    """ + user_message + """

    خروجی JSON:
    """

   data = {
      "model": model,
      "prompt": prompt,
      "stream": False,
      "format": "json",
      "keep_alive": "10m",
      "options": {
         "temperature": 0.3,
         "num_predict": 512,
         "num_ctx": 4096
      }
   }

   request = Request(
      "http://localhost:11434/api/generate",
      data=json.dumps(data, ensure_ascii=False).encode("utf-8"),
      headers={"Content-Type": "application/json"}
   )

   try:
      with urlopen(request) as response:
         result = json.loads(response.read().decode("utf-8"))

         extracted_text = result.get("response", "")

         if not extracted_text:
            return None

         extracted_data = json.loads(extracted_text)

         if not isinstance(extracted_data, dict):
            return None
         print("extracted_data : " + str(extracted_data))
         return extracted_data

   except HTTPError as error:
      print("Ollama API Error:")
      print(error.read().decode("utf-8"))
      raise

   except json.JSONDecodeError as error:
      print("Invalid JSON returned by memory extractor:", error)
      return None