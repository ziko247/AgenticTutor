CONTEXT_KEYS = {"education", "experience", "subject", "goal", "difficulty", "rhythm"}

# Ordre des options de la question « experience » du questionnaire Python v1.
PYTHON_V1_ROUTES = {
    0: "beginner_exempt",
    1: "provisional_level_2",
    2: "provisional_level_2",
    3: "provisional_level_3",
}


def context_decision(language: str, version: int, answers: dict[str, int]) -> str | None:
    if language != "python" or version not in (1, 3) or not CONTEXT_KEYS.issubset(answers):
        return None
    return PYTHON_V1_ROUTES.get(answers["experience"])
