from unittest.mock import patch

from src.evaluation.evaluator import evaluator


def test_evaluator():

    fake_conversation = {
        "messages": [
            {
                "role": "user",
                "content": (
                    "دانشجویی که در چند نیمسال متوالی مشروط شده است، "
                    "تحت چه شرایطی ممکن است از ادامه تحصیل محروم شود؟ "
                    "آیا نوع دوره تحصیلی در این موضوع تأثیر دارد؟"
                )
            },
            {
                "role": "assistant",
                "content": (
                    "در دوره کارشناسی پیوسته، اگر دانشجو در سه "
                    "نیمسال تحصیلی، اعم از متوالی یا متناوب، "
                    "مشروط شود، از ادامه تحصیل محروم می‌شود."
                ),
                "sources": ["ماده ۱۶"]
            }
        ]
    }

    with patch(
        "src.evaluation.evaluator.get_conversation",
        return_value=fake_conversation
    ):

        with patch(
            "src.evaluation.evaluator.add_semantic_similarity",
            side_effect=lambda pairs: pairs
        ):

            result = evaluator("fake_database.db", 1)

    assert result["success"] is True

    assert result["total_pairs"] == 1

    assert result["matched_references"] == 1

    assert result["unmatched_references"] == 0

    pair = result["pairs"][0]

    assert pair["reference"]["id"] == 1

    assert pair["sources"] == ["ماده ۱۶"]

    print("Evaluator test passed!")

    print("Total pairs:", result["total_pairs"])

    print("Matched references:", result["matched_references"])


if __name__ == "__main__":
    test_evaluator()