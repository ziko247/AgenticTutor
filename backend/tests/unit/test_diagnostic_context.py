import pytest

from app.pedagogy.diagnostic import context_decision

CONTEXT = {"education": 1, "subject": 2, "goal": 0, "difficulty": 1, "rhythm": 0, "experience": 0}


@pytest.mark.parametrize(
    ("experience", "expected"),
    [
        (0, "beginner_exempt"),
        (1, "provisional_level_2"),
        (2, "provisional_level_2"),
        (3, "provisional_level_3"),
    ],
)
def test_experience(experience, expected):
    assert context_decision("python", 1, {**CONTEXT, "experience": experience}) == expected


@pytest.mark.parametrize("missing", CONTEXT.keys())
def test_requires_all_six_context_answers(missing):
    answers = {**CONTEXT, "python-0": 0}
    del answers[missing]
    assert context_decision("python", 1, answers) is None


@pytest.mark.parametrize(("language", "version"), [("rust", 1), ("python", 2)])
def test_only_applies_to_known_python_questionnaire(language, version):
    assert context_decision(language, version, CONTEXT) is None
