from src.rag.retrieval import retrieve
from src.rag.reranker import rerank

from pathlib import Path

DB_DIR = Path("data/vector_db")

questions = [
    "دانشجویی که در چند نیمسال متوالی مشروط شده است، تحت چه شرایطی ممکن است از ادامه تحصیل محروم شود؟ آیا نوع دوره تحصیلی در این موضوع تأثیر دارد؟",
    "اگر دانشجو در یک نیمسال تمام واحدهای درسی خود را حذف کند، وضعیت آن نیمسال از نظر سنوات تحصیلی و مشروطی چگونه محاسبه می‌شود؟",
    "دانشجویانی که در یک نیمسال معدل کمتر از حد مجاز کسب می‌کنند، برای انتخاب واحد در نیمسال بعد با چه محدودیت‌هایی مواجه می‌شوند؟ آیا این محدودیت برای تمام مقاطع یکسان است؟",
    "در چه شرایطی دانشجو می‌تواند درخواست حذف ترم بدهد و آیا نیمسال حذف‌شده جزو سنوات مجاز تحصیل محسوب می‌شود؟",
    "اگر دانشجو در امتحان پایان نیمسال یک درس شرکت نکند، نمره آن درس چگونه محاسبه می‌شود و چه شرایطی برای موجه تلقی شدن غیبت وجود دارد؟",
    "دانشجو تحت چه شرایطی می‌تواند در یک درس نمره مردودی خود را با شرکت مجدد در آن درس جبران کند؟ در محاسبه معدل، نمره قبلی و جدید چه تأثیری دارند؟",
    "حداکثر مدت مجاز تحصیل در مقطع کارشناسی چقدر است و در صورت اتمام این مدت، چه شرایطی برای ادامه تحصیل دانشجو وجود دارد؟",
    "در چه شرایطی امکان تغییر رشته برای دانشجو وجود دارد و چه محدودیت‌هایی از نظر تعداد دفعات تغییر رشته یا شرایط آموزشی اعمال می‌شود؟",
    "اگر دانشجو درسی را قبلاً گذرانده باشد و بخواهد مجدداً آن را اخذ کند، چه مقرراتی درباره ثبت نمره و محاسبه معدل وجود دارد؟",
    "چه تفاوتی بین مرخصی تحصیلی، حذف نیمسال و انصراف از تحصیل وجود دارد و هرکدام چه تأثیری بر وضعیت آموزشی و سنوات دانشجو می‌گذارند؟"
]

# Evaluate Reranker
for index, question in enumerate(questions, start=1):

    print("\n" + "=" * 70)
    print(f"Question {index}: {question}")
    print("=" * 70)

    # Retrieve 5 chunks
    chunks = retrieve(
        question=question,
        db_dir=DB_DIR,
        top_k=5
    )

    print(f"\nBefore Reranking ({len(chunks)} chunks):")

    for chunk in chunks:
        print(f"\nID: {chunk['id']}")
        print(f"Distance: {chunk['distance']}")
        print(chunk["text"])

    # Rerank chunks and select top 2
    ranked_chunks = rerank(
        question=question,
        retrieved_chunks=chunks,
        top_k=2
    )

    print(f"\nAfter Reranking ({len(ranked_chunks)} chunks):")

    for chunk in ranked_chunks:
        print(f"\nID: {chunk['id']}")
        print(f"Rerank Score: {chunk['rerank_score']}")
        print(chunk["text"])
