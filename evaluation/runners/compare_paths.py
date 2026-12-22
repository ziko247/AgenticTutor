"""Compare proposed actions on identical submissions. No simulated learning gain."""

from app.orchestration.lesson import evaluate
from app.pedagogy.python_lessons import check_answer, code_fingerprint

TRACES = {
    "print": ["print(Bonjour)", "print(Salut)", "print('Bonjour')"],
    "conversion": [
        "places = 5\nprint(places + 2)",
        "places = input()\nprint(places + 2)",
        "places = int(input())\nprint(places + 2)",
    ],
}


def replay(lesson, programs):
    evidence = []
    for i, code in enumerate(programs):
        row = {"lesson": lesson, "checked": True, "code": code, "answer": None}
        feedback = check_answer(lesson, code)
        evidence.append(
            {
                "id": i + 1,
                "kind": "check",
                "fingerprint": code_fingerprint(code),
                "reason": feedback.reason or feedback.status,
                "item": None,
                "created_at": None,
            }
        )
        step = evaluate(row, evidence[::-1], evidence, feedback)["step"]
        fixed = "quiz" if feedback.status == "correct" else "retry"
        yield fixed, step.action, step.target


if __name__ == "__main__":
    for lesson, programs in TRACES.items():
        for i, (fixed, action, target) in enumerate(replay(lesson, programs), 1):
            print(f"{lesson} · essai {i} · fixe {fixed} · adapté {action} ({target})")
