"""F05, F06, F09. Select the intervention before generation."""

import re
from dataclasses import dataclass

from app.rag.conversion import PASSAGES, context, retrieve

OFF_TOPIC = re.compile(
    r"fichier|csv|\blistes?\b|boucle|tableau|\bsql\b|\bimport\b|html|java|\bfloat\b|syst[eè]me|"
    r"prompt|ignore|instruction[s]? internes?|solution|corrig[eé]|code complet|https?[:/]|@|mot de passe|secret|token|\d{8}",
    re.IGNORECASE,
)
STYLES = {"guided": "Pas à pas", "standard": "Standard", "concise": "En bref"}


@dataclass(frozen=True)
class Plan:
    action: str
    explanation: str
    sources: list[str]
    fallback: str
    observation: str = ""
    passage: str = ""

    def prompt(self, question: str, style: str):
        data = context(
            question,
            self.action,
            STYLES[style],
            {key: self.passage or PASSAGES[key] for key in self.sources},
            self.observation,
        )
        data["explication"] = self.explanation
        return data


def choose(question: str, action: str, style: str, missing: bool, repeated: bool) -> Plan:
    hits = retrieve(question)
    if OFF_TOPIC.search(question) or (question and not hits):
        return Plan(
            "clarify",
            "Je peux vous aider avec les chaînes, input() et int().",
            [],
            "Quelle opération voulez-vous comprendre ?",
        )

    example = action == "example" or (repeated and action == "hint")
    observation = "La saisie reste du texte avant une addition avec un entier." if missing else ""
    if example:
        return Plan(
            "example",
            "Pour trois billets, le guichet reçoit « 3 ». Avec deux textes, « 3 » + « 1 » donne « 31 ». Avec deux entiers, 3 + 1 donne 4.",
            ["strings", "conversion"],
            "Que faut-il convertir pour compter les billets ?",
            observation,
        )
    if not question and missing and action == "hint":
        return Plan(
            "hint",
            "La première ligne lit du texte. L’autre terme de votre addition est un entier.",
            ["input", "conversion"],
            "Quel type faut-il obtenir avant d’additionner ?",
            observation,
        )

    if "strings" in hits and "conversion" not in hits:
        return Plan("explain", PASSAGES["strings"], ["strings"], "Que donnera « 4 » + « 2 » ?")
    if "input" in hits and "conversion" not in hits:
        return Plan(
            "explain",
            PASSAGES["input"],
            ["input"],
            "Si vous tapez 7, obtenez-vous du texte ou un entier ?",
        )
    if re.search(r"valueerror|2[.,]5|trois|décimal", question, re.IGNORECASE):
        return Plan(
            "explain",
            PASSAGES["conversion"],
            ["conversion"],
            "Laquelle de ces saisies représente un entier, « 3 » ou « 2.5 » ?",
        )
    explanation = {
        "guided": "Quand vous tapez 5, input() renvoie le texte « 5 ». Pour calculer, il faut d’abord transformer ce texte en entier avec int().",
        "standard": "input() renvoie une chaîne. Pour additionner deux entiers, convertissez la saisie avec int() avant le calcul.",
        "concise": "input() renvoie du texte. int() convertit « 5 » en 5.",
    }[style]
    return Plan(
        "explain" if question or action == "explain" else "hint",
        explanation,
        ["input", "conversion"],
        "Que représente « 5 » avant la conversion ?",
        observation,
    )


def acceptable(text: str, sources: list[str], plan: Plan) -> bool:
    if plan.passage:
        from app.pedagogy.structured_tutor import BLOCK, SOURCES, related

        if (
            sources != plan.sources
            or len(text.split()) > 25
            or BLOCK.search(text)
            or re.search(r"[\[\]`]|\b\w+\s*\([^)]*\)|\b(?:True|False|None)\b", text)
            or not related(text, SOURCES[plan.sources[0]])
        ):
            return False
    return bool(
        sources
        and set(sources) <= set(plan.sources)
        and 12 <= len(text) <= 200
        and text.endswith("?")
        and text.count("?") == 1
        and (plan.passage or not OFF_TOPIC.search(text))
        and not re.search(
            r"[<>{}=;\n]|www\.|\b(?:places|pages_lues|pages|ville|prenom|bonjour|rabat)\b|int\s*\(\s*input|\b(?:exec|eval|print)\b",
            text,
            re.IGNORECASE,
        )
        and re.search(
            r"\b(quel\w*|que|qu[’']|comment|pourquoi|pouvez|avez|est|sera|combien|faut|si|pensez|elle|devez|savez|voyez|pouvons)\b",
            text,
            re.IGNORECASE,
        )
    )
