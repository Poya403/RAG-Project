from src.evaluation.similarity import add_semantic_similarity

def run_test():
    pairs = [
        # پاسخ کاملاً صحیح
        {
            "question": "سؤال اول",
            "answer": (
                "در دوره کارشناسی پیوسته، اگر دانشجو در سه "
                "نیمسال متوالی یا متناوب مشروط شود، محروم می‌شود."
            ),
            "reference": {
                "expected_answer": (
                    "در دوره کارشناسی پیوسته، اگر دانشجو در سه "
                    "نیمسال تحصیلی، اعم از متوالی یا متناوب، "
                    "مشروط شود، از ادامه تحصیل محروم می‌شود."
                )
            },
            "reference_status": "matched"
        },

        # پاسخ با مفهوم مشابه اما عبارت متفاوت
        {
            "question": "سؤال دوم",
            "answer": (
                "دانشجو با سه بار مشروطی در دوره کارشناسی پیوسته "
                "اجازه ادامه تحصیل نخواهد داشت."
            ),
            "reference": {
                "expected_answer": (
                    "در دوره کارشناسی پیوسته، اگر دانشجو در سه "
                    "نیمسال تحصیلی، اعم از متوالی یا متناوب، "
                    "مشروط شود، از ادامه تحصیل محروم می‌شود."
                )
            },
            "reference_status": "matched"
        },

        # پاسخ اشتباه
        {
            "question": "سؤال سوم",
            "answer": (
                "دانشجو پس از دو نیمسال مشروطی از ادامه تحصیل "
                "محروم می‌شود."
            ),
            "reference": {
                "expected_answer": (
                    "در دوره کارشناسی پیوسته، اگر دانشجو در سه "
                    "نیمسال تحصیلی، اعم از متوالی یا متناوب، "
                    "مشروط شود، از ادامه تحصیل محروم می‌شود."
                )
            },
            "reference_status": "matched"
        },

        # سؤال بدون مرجع
        {
            "question": "سؤال چهارم",
            "answer": "پاسخ آزمایشی",
            "reference": None,
            "reference_status": "not_found"
        }
    ]

    results = add_semantic_similarity(pairs)

    for index, result in enumerate(results, start=1):

        print(f"\nTest {index}")

        print("Question:", result["question"])

        print("Similarity:", result["semantic_similarity"])

        print("Status:", result["similarity_status"])


if __name__ == "__main__":
    run_test()