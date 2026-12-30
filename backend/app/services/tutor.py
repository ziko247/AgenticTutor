"""One local generation at most. No DB connection is held while Ollama responds."""

from collections import deque
from threading import Lock
from time import monotonic
from uuid import UUID

import httpx

from app.core.config import Settings
from app.llm.ollama import Suggestion, generate
from app.pedagogy.conversion_tutor import Plan, acceptable
from app.rag.conversion import PASSAGES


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

    def respond(self, user_id: UUID, lesson: str, plan: Plan, question: str, style: str):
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
                    result = generate(
                        model,
                        {**plan.prompt("" if plan.passage else question, style), "lecon": lesson},
                    )
                    tokens = int(result["eval_count"])
                    suggestion = Suggestion.model_validate_json(result["message"]["content"])
                    if acceptable(suggestion.aide, suggestion.sources, plan) and (
                        not plan.passage
                        or suggestion.aide.casefold().strip(" ?") != question.casefold().strip(" ?")
                    ):
                        followup = suggestion.aide
                        outcome = "generated"
                    else:
                        outcome = "rejected"
            except (httpx.HTTPError, ValueError, KeyError, TypeError, OverflowError):
                outcome = "unavailable"
            finally:
                self.busy.release()

        reply = {
            "action": plan.action,
            "explanation": plan.explanation,
            "question": followup,
            "outcome": outcome,
            "sources": [
                {"lesson": key, "text": plan.passage or PASSAGES[key]} for key in plan.sources
            ],
        }
        trace = {
            "lesson": lesson,
            "action": plan.action,
            "sources": plan.sources,
            "outcome": outcome,
            "model": model,
            "tokens": tokens,
            "elapsed_ms": round((monotonic() - start) * 1000),
        }
        return reply, trace
