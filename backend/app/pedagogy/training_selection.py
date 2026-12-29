"""F04/F07/F08. Replay the selected lesson, including only first tries as BKT observations."""

import ast
from collections import Counter
from dataclasses import dataclass

from app.pedagogy import advanced
from app.pedagogy.exercise_bank import Exercise, printed_text
from app.pedagogy.mastery import INITIAL, update
from app.pedagogy.program_bank import TOPICS as PROGRAM_TOPICS
from app.pedagogy.program_bank import ProgramTask

MIN_TASKS = 8
MIN_FORMATS = 3
LEVELS = ("easy", "medium", "hard")
TOPICS = {
    **PROGRAM_TOPICS,
    **advanced.TOPICS,
    "call": "l’appel de la fonction print",
    "delimiters": "les guillemets autour du texte",
    "spacing": "les espaces dans le message",
    "exact": "les majuscules et la ponctuation",
    "literal": "la différence entre texte et instruction",
    "inner": "les signes à conserver dans le texte",
}
# Within the first lesson, these are foundations, not earlier lessons.
FOUNDATIONS = {"inner": "delimiters", "literal": "delimiters", "spacing": "exact"}


def difficulty_focus(item: Exercise | ProgramTask, answer: str | int) -> str:
    """Prefer a visible mismatch over the author's intended exercise focus."""
    if isinstance(item, ProgramTask):
        return item.focus
    if item.options:
        answer = item.options[answer]
    if item.format == "complete":
        answer = item.starter.replace("___", answer)
    if item.format == "read" or (item.options and item.starter):
        output = answer
    else:
        output = printed_text(answer)
        if output is None:
            try:
                expr = ast.parse(answer, mode="eval").body
            except (SyntaxError, ValueError, RecursionError, UnicodeError):
                return item.focus
            match expr:
                case ast.Call(func=ast.Name(id="print"), args=[ast.Name()]):
                    return "delimiters"
                case ast.Constant() | ast.Name():
                    return "call"
            return item.focus
    if output in (repr(item.output), f'"{item.output}"'):
        return "delimiters"
    if output.replace(" ", "") == item.output.replace(" ", ""):
        return "spacing"
    if output.casefold() == item.output.casefold():
        return "exact"
    return item.focus


@dataclass
class Evidence:
    probability: float
    streak: int
    formats: Counter
    errors: Counter
    focus: str | None
    independent_code: bool


def observe(items: dict[str, Exercise | ProgramTask], history: list[dict]) -> Evidence:
    state = Evidence(INITIAL, 0, Counter(), Counter(), None, False)
    for row in history:
        task = items[row["item"]]
        if row["correct"] or row["assistance"] == "solution":
            state.formats[task.format] += 1
        if row["attempt"] != 1:
            continue
        form = {"quiz": "training_quiz", "read": "transfer"}.get(task.format, "check")
        state.probability = update(state.probability, form, row["correct"])
        if row["correct"]:
            state.streak += 1
            state.independent_code |= task.format in ("write", "debug", "scenario")
            state.errors.pop(task.focus, None)
            state.focus = None
        else:
            state.streak = 0
            state.focus = difficulty_focus(task, row["answer"])
            state.errors[state.focus] += 1
    return state


def target_level(state: Evidence) -> int:
    if state.streak >= 4 and state.probability >= 0.90:
        return 2
    if state.streak >= 2 and state.probability >= 0.80:
        return 1
    return 0


def select(
    items: dict[str, Exercise | ProgramTask], history: list[dict], wait: int, review_focus=None
):
    """Return the task and a public explanation. Input order breaks equal scores."""
    state = observe(items, history)
    count = state.formats.total()
    last = history[-1] if history else None
    pending = last and last["assistance"] in ("hint_1", "hint_2")
    repeated = [key for key, misses in state.errors.items() if misses >= 2]
    focus = review_focus or state.focus or (repeated[-1] if repeated else None)
    ready = (
        count >= MIN_TASKS
        and len(state.formats) >= MIN_FORMATS
        and state.independent_code
        and state.probability >= 0.8
        and state.streak >= 2
        and not repeated
        and not pending
        and not wait
    )

    def decision(task, reason, message, review=False):
        return task, {
            "minimum": MIN_TASKS,
            "formats": len(state.formats),
            "min_formats": MIN_FORMATS,
            "ready": ready,
            "estimate": int(state.probability * 100) if history else None,
            "reason": reason,
            "message": message,
            "review": review,
        }

    if pending:
        return decision(items[last["item"]], "retry", "Reprenez la même question avec l’indice.")
    if not last:
        return decision(
            next(iter(items.values())), "start", "Commençons par un exercice d’écriture."
        )

    seen = {row["item"] for row in history}
    available = {
        key: task
        for key, task in items.items()
        if key not in seen and not (wait and task.format == "quiz")
    }
    # Preserve the reviewed replacement until the corresponding quiz pause ends.
    failed = [items[r["item"]] for r in history if r["assistance"] == "solution"]
    if wait:
        for task in failed:
            if task.format == "quiz":
                available.pop(task.equivalent, None)
    if not available:
        if wait:
            return decision(
                None, "pause", "Les questions restantes seront disponibles après la pause."
            )
        return decision(None, "exhausted", "Vous avez parcouru toute la série.", not ready)

    # Honour the promised variant for a correction, unless repeated difficulty needs a simpler step.
    for task in reversed(failed):
        if (
            not review_focus
            and task.equivalent in available
            and (not repeated or task.format == "quiz")
        ):
            return decision(
                available[task.equivalent],
                "variant",
                "Après la correction, essayez le même objectif sur un autre exemple.",
            )

    pool = list(available.values())
    reason, message = "variety", "Essayez un autre format pour travailler la même notion."
    target = target_level(state)
    if focus:
        # When a foundation is already demonstrated, return to the original difficulty.
        foundation = FOUNDATIONS.get(focus)
        if focus in repeated and foundation and items[last["item"]].focus != foundation:
            simpler = [t for t in pool if t.focus == foundation and t.difficulty == "easy"]
            if simpler:
                return decision(
                    simpler[0],
                    "prerequisite",
                    f"Deux premiers essais ont posé problème sur {TOPICS[focus]}. "
                    f"Reprenons d’abord {TOPICS[foundation]}.",
                    True,
                )
        focused = [t for t in pool if t.focus == focus]
        if focused:
            pool = focused
            target = 0
            if focus in repeated:
                reason = "review"
                message = f"Deux exercices ont posé problème. Revenons sur {TOPICS[focus]}."
            else:
                reason = "reinforce"
                message = f"Vérifions {TOPICS[focus]} sur un autre exemple."
    if count >= MIN_TASKS - 1 and not state.independent_code:
        code = [t for t in available.values() if t.format in ("write", "debug", "scenario")]
        if code and state.streak:
            pool = code
            reason, message = "code", "Essayez maintenant de produire du code sans indice."
    if len(state.formats) < MIN_FORMATS and count >= MIN_TASKS - MIN_FORMATS + len(state.formats):
        fresh = [t for t in available.values() if t.format not in state.formats]
        if fresh:
            pool = fresh
            reason, message = "variety", "Essayez un format que vous n’avez pas encore travaillé."

    previous = items[last["item"]]

    def rank(task):
        level = LEVELS.index(task.difficulty)
        return (
            abs(level - target),
            level,
            task.format == previous.format,
            state.formats[task.format],
        )

    selected = min(pool, key=rank)
    if reason == "variety" and LEVELS.index(selected.difficulty) > LEVELS.index(
        previous.difficulty
    ):
        if target > LEVELS.index(previous.difficulty):
            reason = "challenge"
            message = (
                "Plusieurs réponses justes au premier essai. Essayez un exercice plus difficile."
            )
        else:
            message = "Les exercices plus simples de cette série ont déjà été traités."
    if reason == "variety" and selected.format == previous.format:
        message = "Entraînez-vous sur un nouvel exemple."
    return decision(selected, reason, message, reason == "review")
