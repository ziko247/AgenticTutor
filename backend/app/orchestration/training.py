"""Handle a read or one submission in a single account-scoped transaction."""

from app.pedagogy.training import BANK, ITEMS, Submission, grade, view
from app.repositories.training import append_attempt, load_attempts


def train(database, user_id, submission: Submission | None):
    with database.transaction_for(user_id) as conn:
        history = load_attempts(conn, user_id, BANK.version)
        now = conn.execute("SELECT clock_timestamp()").fetchone()[0]
        current = view(history, now)
        if submission is None:
            return current
        if (
            current["item"] is None
            or submission.item != current["item"]["id"]
            or submission.version != BANK.version
            or submission.sequence != len(history) + 1
        ):
            return None
        item = ITEMS[submission.item]
        correct = grade(item, submission.answer)
        if correct is None:
            return {**current, "unsupported": True}
        number = 1 + sum(row["item"] == item.id for row in history)
        assistance = "none" if correct else ("hint_1", "hint_2", "solution")[number - 1]
        row = append_attempt(conn, user_id, submission, number, correct, assistance)
        if row is None:
            return None
        history.append(row)
        return view(history, row["created_at"], submitted=item)
