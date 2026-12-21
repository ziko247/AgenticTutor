import json
import re
import unicodedata

from app.core.config import BACKEND_DIR

CORPUS = json.loads(
    (BACKEND_DIR.parent / "content/curricula/python/level-1/tutor-sources.json").read_text(
        encoding="utf-8"
    )
)
PASSAGES = CORPUS["passages"]

# Conserver le périmètre des comparaisons historiques de phase 1.
PILOT = {key: PASSAGES[key] for key in ("strings", "input", "conversion")}
TERMS = {
    "strings": r"concat\w*|assembl\w*|coll\w*|espace\w*|deux chaines|deux textes",
    "input": r"input|saisi\w*|clavier|tap\w*|lire|lecture",
    "conversion": r"int|valueerror|convert\w*|conversion\w*|entier\w*|nombre\w*|decimal\w*|addition\w*|ajouter|calcul\w*",
}


def retrieve(question: str) -> dict[str, str]:
    plain = (
        unicodedata.normalize("NFKD", question.lower().replace("’", " "))
        .encode("ascii", "ignore")
        .decode()
    )
    scores = {
        key: len(re.findall(r"\b(?:" + terms + r")\b", plain)) for key, terms in TERMS.items()
    }
    if not any(scores.values()) and re.search(r"\b(chaines?|textes?|guillemets?)\b", plain):
        scores["strings"] = 1
    return {
        key: PASSAGES[key] for key in sorted(scores, key=scores.get, reverse=True) if scores[key]
    }


def context(question: str, action: str, style: str, passages: dict, reason: str = "") -> dict:
    return {
        "question": question,
        "action": action,
        "style": style,
        "observation": reason,
        "passages": passages,
    }
