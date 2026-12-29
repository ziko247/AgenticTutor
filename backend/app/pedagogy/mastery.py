"""F04/F07/F11. Replay account evidence in ascending event order."""

from app.pedagogy.adaptation import assistance, identifiable

# Pilot assumptions, not fitted parameters. See evaluation/phase-3.md.
VERSION = "python-bkt-v1"
INITIAL = 0.25
LEARN = 0.12
SLIP = 0.10
GUESS = {"check": 0.10, "quiz": 1 / 3, "transfer": 0.15, "training_quiz": 1 / 4}
PREREQUISITES = {
    "print": (),
    "assignment": ("print",),
    "arithmetic": ("assignment",),
    "strings": ("assignment",),
    "input": ("strings",),
    "conversion": ("input", "arithmetic"),
}


def predict(prior: float, form: str) -> float:
    return prior * (1 - SLIP) + (1 - prior) * GUESS[form]


def update(prior: float, form: str, correct: bool) -> float:
    known = prior * (1 - SLIP if correct else SLIP)
    unknown = (1 - prior) * (GUESS[form] if correct else 1 - GUESS[form])
    posterior = known / (known + unknown)
    return posterior + (1 - posterior) * LEARN


def summarize(lesson, events):
    probability = INITIAL
    timeline = []
    seen, assisted, forms = set(), set(), set()
    successes = hints = 0
    helped = False
    updated = None
    for event in events:
        kind, reason = event["kind"], event["reason"]
        if assistance(event):
            hints += kind == "help" and event["action"] == "hint"
            helped = True
            continue
        if kind == "practice" and event["action"] == "review":
            helped = True
            continue
        if kind == "check" and identifiable(lesson, reason):
            form, item, correct, supported = "check", "check", reason == "correct", helped
        elif kind == "quiz" and reason in ("correct", "incorrect"):
            # The comprehension question has a different prompt and no hint button.
            form, item, correct, supported = "quiz", "quiz", reason == "correct", False
        elif (
            kind == "practice"
            and event["action"] == "transfer"
            and event["item"] in (f"v1-{lesson}-1", f"v1-{lesson}-2")
            and event["outcome"] in ("correct", "incorrect")
        ):
            form, item = "transfer", event["item"]
            correct, supported = event["outcome"] == "correct", reason != "unassisted"
        else:
            continue
        if item in seen:
            continue
        seen.add(item)
        if supported:
            assisted.add(item)
            continue
        probability = update(probability, form, correct)
        successes += correct
        forms.add(form)
        updated = event["created_at"]
        timeline.append(
            {"form": form, "correct": correct, "estimate": round(100 * probability), "at": updated}
        )

    count = len(seen) - len(assisted)
    if not count:
        status = "unknown"
    elif count == 1:
        status = "initial"
    elif probability >= 0.8 and successes >= 2 and len(forms) >= 2:
        status = "likely"
    elif probability < 0.5:
        status = "review"
    else:
        status = "developing"
    return {
        "lesson": lesson,
        "status": status,
        "estimate": round(100 * probability) if count else None,
        "success_rate": round(100 * successes / count) if count else None,
        "observations": count,
        "successes": successes,
        "forms": sorted(forms),
        "assisted": len(assisted),
        "hints": hints,
        "updated_at": updated,
        "timeline": timeline,
    }


def choose_next(skills, completed, pending):
    """Prioritize unfinished prerequisites, then a fresh task for a fragile skill."""
    eligible = [key for key, required in PREREQUISITES.items() if completed.issuperset(required)]
    active = [key for key in eligible if key not in completed]
    for key in active:
        for required in PREREQUISITES[key]:
            if required in pending and skills[required]["status"] != "likely":
                return {
                    "lesson": required,
                    "section": "exercise",
                    "reason": "prerequisite",
                    "before": key,
                }
    if active:
        # Prefer work already attempted. Ties follow the course order.
        key = min(
            active,
            key=lambda k: skills[k]["estimate"] if skills[k]["estimate"] is not None else 101,
        )
        skill = skills[key]
        if key in pending:
            return {"lesson": key, "section": "exercise", "reason": "practice"}
        if skill["observations"] or skill["assisted"]:
            return {"lesson": key, "section": "exercise", "reason": "continue"}
        return {"lesson": key, "section": "lesson-title", "reason": "discover"}
    for key in eligible:
        if key in pending and skills[key]["status"] != "likely":
            return {"lesson": key, "section": "exercise", "reason": "practice"}
    weak = [skill for skill in skills.values() if skill["status"] in ("review", "developing")]
    if weak:
        lowest = min(weak, key=lambda s: s["estimate"])
        return {"lesson": lowest["lesson"], "section": "explanation", "reason": "review"}
    return None


def profile(observed, completed, pending):
    skills = {lesson: observed.get(lesson) or summarize(lesson, []) for lesson in PREREQUISITES}
    return {
        "version": VERSION,
        "skills": list(skills.values()),
        "recommendation": choose_next(skills, completed, pending),
    }
