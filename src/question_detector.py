import numpy as np

class QuestionTypeDetector:
    def __init__(self, model):
        self.model = model

        # Training examples for each category
        self.examples = {
            "PERSONAL": [
                "من دانشجوی چه رشته‌ای هستم؟",
                "معدل من چقدر است؟",
                "من در چه ترمی تحصیل می‌کنم؟",
                "نام دانشگاه من چیست؟",
                "چه مهارت‌هایی دارم؟",
                "علاقه‌مندی‌های من چیست؟",
                "رشته من مهندسی کامپیوتر است.",
                "من ترم پنجم هستم.",
                "معدل کل من ۱۷ است.",
                "من به هوش مصنوعی علاقه دارم."
            ],

            "REGULATION": [
                "حداقل واحد انتخابی چند واحد است؟",
                "شرایط مشروط شدن چیست؟",
                "سنوات مجاز تحصیل چند ترم است؟",
                "شرایط حذف اضطراری چیست؟",
                "حداکثر واحد انتخابی در تابستان چقدر است؟",
                "قوانین انتخاب واحد چیست؟",
                "دانشجو در هر نیمسال چند واحد باید انتخاب کند؟",
                "شرایط معرفی به استاد چیست؟",
                "قوانین مرخصی تحصیلی چیست؟",
                "شرایط حذف و اضافه چیست؟"
            ],

            "HYBRID": [
                "با توجه به ترم من چه درس‌هایی انتخاب کنم؟",
                "با توجه به معدل من آیا مشروط شده‌ام؟",
                "من ترم پنجم هستم؛ شرایط انتخاب واحدم چیست؟",
                "با توجه به وضعیت تحصیلی من چه قوانینی شامل من می‌شود؟",
                "آیا با معدل من امکان انتخاب واحد بیشتر وجود دارد؟",
                "با توجه به رشته من چه شرایطی برای فارغ‌التحصیلی دارم؟",
                "با توجه به نمرات من آیا می‌توانم فارغ‌التحصیل شوم؟",
                "با توجه به تعداد واحدهای گذرانده من چقدر تا فارغ‌التحصیلی فاصله دارم؟",
                "با توجه به معدل و ترم تحصیلی من چه محدودیت‌هایی دارم؟",
                "آیا با وضعیت تحصیلی من امکان استفاده از این قانون وجود دارد؟"
            ]
        }

        # Generate example embeddings only once
        self.labels = []
        passages = []

        for category, questions in self.examples.items():
            for question in questions:
                self.labels.append(category)
                passages.append("passage: " + question)

        self.example_embeddings = self.model.encode(
            passages,
            normalize_embeddings=True,
            show_progress_bar=False
        )

    def detect(self, question):
        question_embedding = self.model.encode(["query: " + question], normalize_embeddings=True, show_progress_bar=False)[0]
        similarities = np.dot(self.example_embeddings, question_embedding)
        best_index = np.argmax(similarities)

        return self.labels[best_index]
