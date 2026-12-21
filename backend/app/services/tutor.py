"""One local generation at most. No DB connection is held while Ollama responds."""

from collections import deque
from threading import Lock
from time import monotonic
from uuid import UUID

import httpx

from app.core.config import Settings
from app.core.database import Database
from app.llm.ollama import Suggestion, generate
from app.pedagogy.adaptation import observed, recommend
from app.pedagogy.conversion_tutor import acceptable
from app.pedagogy.lesson_tutor import intervention
from app.rag.conversion import PASSAGES
from app.repositories.tutor import load_context, record_help


class Tutor:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.busy = Lock()
        # shortcut: single local worker, share quotas in the database before scaling.
        self.recent: deque[tuple[float, UUID]] = deque()

    def _reserve(self, user_id: UUID) -> bool:
        now = monotonic()
        while self.recent and self.recent[0][0] <= now - 60:
            self.recent.popleft()
        if (
            len(self.recent) >= self.settings.tutor_calls_per_minute
            or sum(uid == user_id for _, uid in self.recent) >= self.settings.tutor_user_per_minute
        ):
            return False
        self.recent.append((now, user_id))
        return True

    def help(
        self,
        database: Database,
        user_id: UUID,
        revision: int,
        question: str,
        action: str,
        lesson: str = "conversion",
    ):
        intro = lesson == "introduction"
        row = (
            {"checked": False, "style": "standard", "events": []}
            if intro
            else load_context(database, user_id, revision, lesson)
        )
        if not row:
            return None
        events = row["events"]
        reason, count = observed(row, events)
        repeated = count >= 2 and reason != "correct"
        style = "guided" if repeated else row["style"]
        plan = intervention(lesson, question, action, style, reason, repeated)
        start = monotonic()
        model = None
        tokens = None
        followup = plan.fallback
        if not plan.sources:
            outcome = "abstained"
        elif not self.settings.tutor_enabled:
            outcome = "disabled"
        elif not self.busy.acquire(blocking=False):
            outcome = "busy"
        else:
            try:
                if not self._reserve(user_id):
                    outcome = "quota"
                else:
                    model = self.settings.tutor_model
                    result = generate(model, {**plan.prompt(question, style), "lecon": lesson})
                    tokens = int(result["eval_count"])
                    suggestion = Suggestion.model_validate_json(result["message"]["content"])
                    if acceptable(suggestion.aide, suggestion.sources, plan):
                        followup = suggestion.aide
                        outcome = "generated"
                    else:
                        outcome = "rejected"
            except (httpx.HTTPError, ValueError, KeyError, TypeError, OverflowError):
                outcome = "unavailable"
            finally:
                self.busy.release()

        reason = (
            f"repeated_{lesson}"
            if repeated and action == "hint" and plan.action == "example"
            else reason or "request"
        )
        logged = (
            None
            if intro
            else record_help(
                database,
                user_id,
                revision,
                {
                    "lesson": lesson,
                    "reason": reason,
                    "action": plan.action,
                    "sources": plan.sources,
                    "outcome": outcome,
                    "model": model,
                    "tokens": tokens,
                    "elapsed_ms": round((monotonic() - start) * 1000),
                },
            )
        )
        if not intro and not logged:
            return None
        event = {
            "id": logged,
            "item": None,
            "kind": "help",
            "outcome": outcome,
            "action": plan.action,
        }
        return {
            "practice": recommend(row, [event, *events]),
            "action": plan.action,
            "reason": reason,
            "explanation": plan.explanation,
            "question": followup,
            "outcome": outcome,
            "sources": [{"lesson": key, "text": PASSAGES[key]} for key in plan.sources],
        }
