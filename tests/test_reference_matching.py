from src.evaluation.evaluator import (normalize_text, find_reference_answer, load_reference_answers)

def test_normalize_text():
    text1 = "دانشجو در نیمسال تحصیلی"
    text2 = "دانشجو  در  نیمسال تحصيلي"

    assert normalize_text(text1) == normalize_text(text2)


def test_reference_matching():
    references = load_reference_answers()

    question = (
        "دانشجویی که در چند نیمسال متوالی مشروط شده است، "
        "تحت چه شرایطی ممکن است از ادامه تحصیل محروم شود؟ "
        "آیا نوع دوره تحصیلی در این موضوع تأثیر دارد؟"
    )

    result = find_reference_answer(question, references)

    assert result is not None
    assert result["id"] == 1


def test_unmatched_question():
    references = load_reference_answers()

    question = "آیا دانشگاه در روزهای تعطیل باز است؟"

    result = find_reference_answer(question, references)

    assert result is None


if __name__ == "__main__":
    test_normalize_text()
    test_reference_matching()
    test_unmatched_question()

    print("All reference matching tests passed!")