"""Handle a training or assessment turn in one account-scoped transaction."""

from app.pedagogy.assessment import EXAM, PASS, assessment_state, questions, results
from app.pedagogy.structured_tutor import choose
from app.pedagogy.training import BANK, Submission, grade, training_item, view
from app.repositories import assessment
from app.repositories.training import append_attempt, load_attempts
from app.repositories.tutor import training_context


def session(history, now, exam, lesson, submitted=None):
    focus = None
    if exam and exam["score"] is not None and exam["score"] < PASS:
        _, missed = results(exam["series"], exam["answers"], lesson)
        offset = sum(r["attempt"] == 1 for r in history[exam["training_sequence"] :])
        if offset < 2:
            focus = missed[offset]
    data = view(history, now, submitted, focus, lesson)
    state = assessment_state(exam, data["plan"], len(history), lesson)
    data["exam"] = state
    data["plan"]["ready"] = state["status"] == "ready"
    if state["status"] == "active":
        data["item"] = None
    return data


def train(database, user_id, submission: Submission | None, start=None, lesson="print"):
    with database.transaction_for(user_id) as conn:
        exam = assessment.latest(conn, user_id, EXAM.version, lesson)
        history = load_attempts(conn, user_id, BANK.version, lesson)
        now = conn.execute("SELECT clock_timestamp()").fetchone()[0]
        current = session(history, now, exam, lesson)
        state = current["exam"]
        if start is not None:
            if submission or state["status"] != "ready" or start != current["sequence"]:
                return None
            exam = assessment.start(
                conn, user_id, EXAM.version, state["series"], len(history), lesson
            )
            return session(history, now, exam, lesson)
        if submission is None:
            return current
        if submission.version != BANK.version or submission.sequence != current["sequence"]:
            return None
        if state["status"] == "active":
            task = questions(exam["series"], lesson)[len(exam["answers"])]
            if submission.item != task.id:
                return None
            if grade(task, submission.answer) is None:
                return {**current, "unsupported": True}
            exam["answers"].append(submission.answer)
            if len(exam["answers"]) == 5:
                exam["score"], _ = results(exam["series"], exam["answers"], lesson)
            assessment.record(
                conn, user_id, EXAM.version, exam, (exam["score"] or 0) >= PASS, lesson
            )
            return session(history, now, exam, lesson)
        if current["item"] is None or submission.item != current["item"]["id"]:
            return None
        item = training_item(submission.item)
        correct = grade(item, submission.answer)
        if correct is None:
            return {**current, "unsupported": True}
        number = 1 + sum(row["item"] == item.id for row in history)
        assistance = "none" if correct else ("hint_1", "hint_2", "solution")[number - 1]
        row = append_attempt(conn, user_id, submission, number, correct, assistance, lesson)
        if row is None:
            return None
        history.append(row)
        return session(history, row["created_at"], exam, lesson, item)


def ask_structured(database, user_id, body, tutor):
    args = (database, user_id, body.lesson, BANK.version)
    row = training_context(*args)
    if not row or row[1] + 1 != body.revision:
        return None
    style, _, item, attempt, correct, assistance = row
    focus = training_item(item).focus if item and not correct and assistance != "solution" else None
    plan = choose(body.lesson, body.question, body.action, style, focus, attempt if focus else 0)
    reply, _ = tutor.respond(user_id, body.lesson, plan, body.question, style)
    if training_context(*args) != row:
        return None
    reason = "repeated_error" if focus and attempt == 2 and plan.action == "example" else "request"
    return {**reply, "reason": reason, "practice": None, "step": None}
