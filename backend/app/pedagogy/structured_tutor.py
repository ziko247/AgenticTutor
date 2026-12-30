"""F05–F07. The lesson identifies the passage. Raw learner answers never enter the prompt."""

import json
import re
import unicodedata

from app.core.config import BACKEND_DIR
from app.pedagogy.advanced import LEVELS, TOPICS
from app.pedagogy.conversion_tutor import Plan

BLOCK = re.compile(
    r"solution|corrig[eé]|donne.{0,18}(?:code|r[eé]ponse)|prompt|ignor|secret|mot de passe|https?[:/]|@|\d{8}|instructions? internes?|code complet|\b(?:exec|eval|sql|html|java)\b",
    re.IGNORECASE,
)


def corpus():
    passages = {}
    for level, order in LEVELS.items():
        data = json.loads(
            (
                BACKEND_DIR.parent / f"content/curricula/python/level-{level}/tutor-sources.json"
            ).read_bytes()
        )
        if (
            data["level"] != level
            or data["review"] not in ("pilot", "approved")
            or tuple(data["passages"]) != order
        ):
            raise ValueError("Unexpected tutor corpus")
        passages.update(data["passages"])
    return passages


SOURCES = corpus()


def related(text, source):
    plain = unicodedata.normalize("NFKD", text.lower()).encode("ascii", "ignore").decode()
    return any(
        re.search(r"\b" + term + (r"\b" if len(term) < 4 else ""), plain)
        for term in source["terms"].split()
    )


def choose(lesson, question, action, style, focus, attempt):
    source = SOURCES[lesson]
    if BLOCK.search(question) or (question and not related(question, source)):
        return Plan(
            "clarify",
            "Je peux vous aider à raisonner sur la leçon ouverte, sans donner la solution.",
            [],
            "Quel point de la leçon souhaitez-vous revoir ?",
        )
    if question:
        action = "explain"
    if attempt >= 2 and action == "hint":
        action = "example"
    observation = f"Difficulté observée sur {TOPICS[focus]}." if focus else ""
    if action == "example":
        text = source["example"]
    elif action == "hint":
        text = (f"Vérifiez {TOPICS[focus]}. " if focus else "") + source["question"]
    else:
        text = source["text"]
    if style == "guided" and action != "example":
        text += " " + source["example"]
    fallback = (
        source["question"]
        if action != "hint"
        else "Comment appliqueriez-vous cette règle à un autre exemple ?"
    )
    return Plan(action, text, [lesson], fallback, observation, source["text"])
