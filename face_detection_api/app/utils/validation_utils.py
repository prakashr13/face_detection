def is_valid(answer: str, answer_keywords: list = ["yes"]) -> bool:
    """Validate if the answer contains any of the specified keywords."""
    answer = answer.lower()
    answer = answer.split("assistant")[-1]
    return any(word in answer for word in answer_keywords)