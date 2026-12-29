from app.pedagogy.level_test import evaluate, present
from app.repositories import level_tests as repo


def advance(database, user_id, body):
    level = body.level
    with database.transaction_for(user_id) as conn:
        if repo.lock_level(conn, user_id) != level:
            raise PermissionError
        count, latest, times, now = repo.snapshot(conn, user_id, level)
        state = present(level, count, latest, times, now)
        if body.action == "read":
            return state
        if body.series != state.get("series"):
            return None
        if body.action == "start":
            if state["status"] != "ready":
                return None
            repo.start(conn, user_id, level, body.series)
            latest = {"series": body.series, "score": None, "answers": []}
        else:
            if state["status"] != "active" or body.position != state["position"] or not body.answer:
                return None
            latest["answers"].append(body.answer)
            if len(latest["answers"]) == state["total"]:
                latest["score"], _ = evaluate(level, body.series, latest["answers"])
                times.append(now)
            repo.record(conn, user_id, level, body.series, latest["answers"], latest["score"], now)
        return present(level, count, latest, times, now)
