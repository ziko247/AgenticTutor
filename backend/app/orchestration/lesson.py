"""F05–F11, F15. One student action per turn. Never execute a suggested step automatically."""

from app.pedagogy.adaptation import assistance, grade, observed, recommend, success_window
from app.pedagogy.analytics import activity
from app.pedagogy.conversion_tutor import Plan
from app.pedagogy.lesson_tutor import intervention
from app.pedagogy.mastery import VERSION, profile, summarize
from app.pedagogy.python_lessons import QUIZ_ANSWERS, check_answer, code_fingerprint
from app.pedagogy.routing import POLICY, choose_step
from app.repositories.lessons import load_progress, save_progress, unlocked
from app.repositories.tutor import (
    history,
    load_context,
    load_evidence,
    record_decision,
    record_help,
    record_practice,
    still_current,
)


def evaluate(row, events, evidence, feedback):
    skill = summarize(row["lesson"], evidence)
    task = recommend(row, events)
    step = choose_step(row, events, feedback, task, skill)
    return {"mastery": skill, "practice": task, "step": step}


def advance(conn, user_id, row, feedback, event_id):
    lesson = row["lesson"]
    if not row["checked"] and not event_id and row.get("answer") is None:
        return {"mastery": None, "practice": None, "step": None}
    state = evaluate(
        row, history(conn, user_id, lesson), load_evidence(conn, user_id, lesson), feedback
    )
    if event_id and state["step"]:
        record_decision(
            conn, event_id, POLICY, VERSION, state["step"], state["mastery"], state["practice"]
        )
    return state


def progress(database, user_id):
    return evaluate_rows(load_progress(database, user_id))


def evaluate_rows(rows):
    for row in rows:
        feedback = check_answer(row["lesson"], row["code"]) if row["checked"] else None
        row.update(evaluate(row, row.pop("events"), row.pop("evidence"), feedback))
        row["feedback"] = feedback
    return rows


def overview(database, user_id):
    rows = load_progress(database, user_id)
    report = activity(rows)
    evaluate_rows(rows)
    completed = {r["lesson"] for r in rows if r["completed"]}
    pending = {r["lesson"] for r in rows if r["practice"] and r["practice"].get("item")}
    report_profile = profile({r["lesson"]: r["mastery"] for r in rows}, completed, pending)
    suggestion = report_profile["recommendation"]
    if suggestion and suggestion["lesson"] not in unlocked(completed):
        report_profile["recommendation"] = None
    first = next((r for r in rows if r["lesson"] == "print"), {})
    return {
        **report_profile,
        "training": first.get("training"),
        "exam_score": first.get("exam_score"),
        "activity": report,
        "progress": [{key: r[key] for key in ("lesson", "section", "completed")} for r in rows],
    }


def submit(database, user_id, body):
    feedback = check_answer(body.lesson, body.code) if body.checked else None
    quiz_ok = body.answer == QUIZ_ANSWERS[body.lesson]
    passed = (
        body.lesson != "print" and feedback is not None and feedback.status == "correct" and quiz_ok
    )
    draft = body.model_dump(exclude={"submit", "solution", "quiz"})
    draft["events"] = []
    if body.solution:
        draft["events"].append(("solution", "opened"))
    if body.submit and feedback:
        draft["events"].append(("check", feedback.reason or feedback.status))
        draft["fingerprint"] = code_fingerprint(body.code)
    if body.quiz and body.answer is not None:
        draft["events"].append(("quiz", "correct" if quiz_ok else "incorrect"))
    with database.transaction_for(user_id) as conn:
        saved = save_progress(conn, user_id, draft, passed)
        if saved is None:
            return None
        completed, event_id = saved
        state = advance(conn, user_id, draft, feedback, event_id)
        return {"completed": completed, "feedback": feedback, **state}


def practice(database, user_id, body):
    row = load_context(database, user_id, body.revision, body.lesson)
    if not row:
        return None
    events = row["events"]
    task = recommend(row, events)
    if not task or task.get("item") != body.item:
        return None
    correct = grade(body.item, body.answer)
    start = (
        success_window(events)[0]
        if task["mode"] == "transfer"
        else next(e["id"] for e in events if e["kind"] == "check")
    )
    assisted = any(assistance(e) and e["id"] > start for e in events)
    event = {
        **body.model_dump(exclude={"answer"}),
        "reason": "assisted" if assisted else "unassisted",
        "action": task["mode"],
        "outcome": "correct" if correct else "incorrect",
    }
    with database.transaction_for(user_id) as conn:
        if not still_current(conn, user_id, row, body.revision):
            return None
        event_id = record_practice(conn, user_id, event)
        if not event_id:
            return None
        feedback = check_answer(body.lesson, row["code"])
        return {"correct": correct, **advance(conn, user_id, row, feedback, event_id)}


def plan_help(row, question, action):
    reason, count = observed(row, row["events"])
    skill = summarize(row["lesson"], row["evidence"])
    repeated = count >= 2 and reason != "correct"
    guided = repeated or skill["status"] == "review"
    style = "guided" if guided else row["style"]
    if not question and action == "hint" and row["checked"] and not reason:
        plan = Plan(
            "clarify",
            "Je ne peux pas identifier cette difficulté avec certitude.",
            [],
            "Pouvez-vous préciser le résultat que vous attendiez ?",
        )
    else:
        plan = intervention(
            row["lesson"],
            question,
            action,
            style,
            reason,
            repeated or (guided and bool(reason) and reason != "correct"),
        )
    if repeated and action == "hint" and plan.action == "example":
        reason = f"repeated_{row['lesson']}"
    return plan, style, reason or "request"


def ask(database, user_id, body, tutor):
    if body.lesson == "introduction":
        plan = intervention(body.lesson, body.question, body.action, "standard", None, False)
        reply, _ = tutor.respond(user_id, body.lesson, plan, body.question, "standard")
        return {**reply, "reason": "request", "step": None, "practice": None}
    row = load_context(database, user_id, body.revision, body.lesson)
    if not row:
        return None
    plan, style, reason = plan_help(row, body.question, body.action)
    # No open database transaction while waiting for the single optional model call.
    reply, trace = tutor.respond(user_id, body.lesson, plan, body.question, style)
    with database.transaction_for(user_id) as conn:
        if not still_current(conn, user_id, row, body.revision):
            return None
        event_id = record_help(conn, user_id, body.revision, {**trace, "reason": reason})
        if not event_id:
            return None
        feedback = check_answer(body.lesson, row["code"]) if row["checked"] else None
        return {**reply, "reason": reason, **advance(conn, user_id, row, feedback, event_id)}
