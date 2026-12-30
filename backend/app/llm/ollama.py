"""Ollama local, sans proxy réseau ni outil d'exécution."""

import json
from typing import Literal

import httpx
from pydantic import BaseModel, ConfigDict, Field

from app.core.config import BACKEND_DIR
from app.pedagogy.advanced import LESSONS, AdvancedLesson, IntermediateLesson
from app.pedagogy.python_lessons import Lesson

OLLAMA = "http://127.0.0.1:11434/api"
PROMPT = (BACKEND_DIR / "app/prompts/conversion_v1.txt").read_text(encoding="utf-8")
QUESTION_PROMPT = (BACKEND_DIR / "app/prompts/conversion_v3.txt").read_text(encoding="utf-8")
Model = Literal["qwen3.5:4b", "qwen3.5:9b"]
LESSON_PROMPT = (BACKEND_DIR / "app/prompts/lessons_v4.txt").read_text(encoding="utf-8")
STRUCTURED_PROMPT = (BACKEND_DIR / "app/prompts/lessons_v5.txt").read_text(encoding="utf-8")


class Suggestion(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    aide: str = Field(max_length=600)
    sources: list[Lesson | IntermediateLesson | AdvancedLesson] = Field(max_length=3)


def generate(model: Model, context: dict, *, timeout: float = 13, seed: int = 19) -> dict:
    response = httpx.post(
        f"{OLLAMA}/chat",
        trust_env=False,
        timeout=timeout,
        json={
            "model": model,
            "stream": False,
            "think": False,
            "format": Suggestion.model_json_schema(),
            "messages": [
                {
                    "role": "system",
                    "content": STRUCTURED_PROMPT
                    if context.get("lecon") in LESSONS
                    else LESSON_PROMPT
                    if "lecon" in context
                    else QUESTION_PROMPT
                    if "explication" in context
                    else PROMPT,
                },
                {"role": "user", "content": json.dumps(context, ensure_ascii=False)},
            ],
            "options": {"temperature": 0.2, "seed": seed, "num_ctx": 2048, "num_predict": 200},
        },
    )
    response.raise_for_status()
    return response.json()
