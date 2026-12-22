"""F11–F13. Derive activity from recorded events, never from draft saves."""

from collections import defaultdict
from datetime import timedelta

from app.pedagogy.adaptation import TOPICS, topic


def activity(rows):
    events = sorted((e for row in rows for e in row["evidence"]), key=lambda e: e["created_at"])
    sessions = []
    mistakes = defaultdict(set)
    for event in events:
        at, lesson = event["created_at"], event["lesson"]
        if not sessions or at - sessions[-1]["end"] >= timedelta(minutes=30):
            sessions.append({"start": at, "end": at, "lessons": [], "attempts": 0, "requests": 0})
        session = sessions[-1]
        session["end"] = at
        if lesson not in session["lessons"]:
            session["lessons"].append(lesson)
        kind, reason = event["kind"], event["reason"]
        session["attempts"] += kind in ("check", "quiz", "practice")
        session["requests"] += kind == "help"
        if kind == "check" and event.get("fingerprint") and reason in (*TOPICS, "addition"):
            mistakes[topic(lesson, reason), reason].add(event["fingerprint"])

    return {
        "sessions": len(sessions),
        "recent": sessions[-3:][::-1],
        "recurring": [
            {"lesson": lesson, "reason": reason, "count": len(variants)}
            for (lesson, reason), variants in mistakes.items()
            if len(variants) >= 2
        ],
    }
