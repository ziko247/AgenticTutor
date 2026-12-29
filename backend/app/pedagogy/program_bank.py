"""French two-line Python activities for lessons 2–6. No execution of learner code."""

import ast
import json
from dataclasses import dataclass

from app.core.config import BACKEND_DIR

ROOT = BACKEND_DIR.parent
TRAINING = json.loads((ROOT / "content/exercises/python/level-1/programs.json").read_bytes())
ASSESSMENT = json.loads(
    (ROOT / "evaluation/datasets/lesson-assessments/python/level-1/programs.json").read_bytes()
)
for data, purpose in ((TRAINING, "training"), (ASSESSMENT, "assessment")):
    if (
        data["purpose"] != purpose
        or data["version"] != 1
        or data["review"] not in {"pilot", "approved"}
    ):
        raise ValueError("Unexpected Python activity bank")

TOPICS = {
    "binding": "le sens de l’affectation",
    "reference": "le nom de la variable dans print",
    "number": "la différence entre un entier et un texte",
    "addition": "l’addition avec une variable",
    "term": "le nombre à ajouter",
    "join": "l’ordre des chaînes",
    "separator": "les espaces dans le message",
    "keyboard": "la lecture au clavier",
    "reuse": "la réutilisation de la saisie",
    "cast": "la conversion avec int",
}
FOCI = {
    "assignment": ("binding", "reference", "number"),
    "arithmetic": ("addition", "term", "reference"),
    "strings": ("join", "separator", "reference"),
    "input": ("keyboard", "reuse", "join"),
    "conversion": ("cast", "addition", "keyboard"),
}
HINTS = {
    "binding": "À gauche de =, placez le nom qui conservera la valeur.",
    "reference": "Sans guillemets, un nom désigne sa valeur. Entre guillemets, il reste du texte.",
    "number": "Pour garder un entier, écrivez les chiffres sans guillemets.",
    "addition": "Placez le calcul dans print. Le premier nombre est déjà dans la variable.",
    "term": "Repérez la quantité de départ et celle qui vient s’y ajouter.",
    "join": "Avec deux chaînes, + conserve l’ordre des caractères.",
    "separator": "Le signe + n’insère aucun espace. Vérifiez les limites du texte fixe.",
    "keyboard": "Appelez input sans argument pour lire la réponse au clavier.",
    "reuse": "Utilisez le nom de la variable pour que le résultat suive la saisie.",
    "cast": "input renvoie du texte. Convertissez la saisie avant l’addition.",
}
# One pair of different examples per slot. Each pair shares a focus and difficulty.
FORMATS = ("write", "quiz", "read", "complete", "debug", "scenario")
SLOTS = (
    ("easy", FORMATS + ("quiz", "read", "complete")),
    ("medium", FORMATS + ("debug", "read", "quiz", "write")),
    ("hard", FORMATS),
)


@dataclass(frozen=True)
class ProgramTask:
    id: str
    format: str
    difficulty: str
    focus: str
    prompt: str
    starter: str | None
    options: list[str] | None
    answer: str | int
    output: str
    explanation: str
    hints: list[str] | None
    equivalent: str | None
    solutions: tuple[str, ...]


def build(lesson, number, kind, level, focus, *, exam=False, review=False):
    data = ASSESSMENT if exam else TRAINING
    index = number - 1
    offset = list(FOCI).index(lesson)
    name = data["counts"][(index + 3 * offset) % len(data["counts"])]
    value = number + (200 if exam else 0) + (1000 if review else 0) + offset * 10
    extra = (number * 3) % 8 + 2
    if extra == value:
        extra += 1
    sample = ""
    alternatives = []
    if level == "hard":
        name += "_jour"
    if lesson in ("strings", "input"):
        name, text, prefix = data["labels"][
            (index + (4 if lesson == "input" else 0)) % len(data["labels"])
        ]
        cycle = index // len(data["labels"])
        if cycle or review:
            prefix = f"N°{value} · " + prefix
        if level == "hard":
            prefix = "Billet · " + prefix
        if focus == "separator" and not prefix.endswith(" "):
            prefix += " "
        if lesson == "input":
            source = "input()"
            sample = f" La saisie simulée est `{text}`."
            instruction = f"Lisez la réponse dans `{name}` avec input() sans argument."
        else:
            source = repr(text)
            instruction = f"Affectez le texte `{text}` à `{name}`."
        output = prefix + text
        expr = f"{prefix!r} + {name}"
        instruction += f" Avec + et la variable, affichez `{output}`."
        distractors = [text, text + prefix, prefix + name]
        wrong = {
            "join": f"{name} + {prefix!r}",
            "separator": f"{prefix.rstrip()!r} + {name}",
            "reference": f"{prefix!r} + {name!r}",
            "reuse": f"{prefix!r} + {text!r}",
        }.get(focus)
        if level == "hard":
            expr += " + ' !'"
            if wrong:
                wrong += " + ' !'"
            distractors[0] = output
            output += " !"
            instruction += " Ajoutez ensuite ` !` à la fin de la même ligne, avec un deuxième +."
        explanation = f"La partie fixe {prefix!r} précède la valeur de {name}. Le message obtenu est {output!r}."
        hole = {"join": "+", "separator": repr(prefix), "keyboard": source}.get(focus, name)
    elif lesson == "assignment":
        source, expr, output = str(value), name, str(value)
        instruction = f"Associez l’entier `{value}` au nom `{name}`, puis affichez la valeur de cette variable."
        distractors = [name, f"{name} = {value}", f"'{value}'"]
        wrong = repr(name)
        explanation = f"Le nom {name} désigne l’entier {value}. print affiche sa valeur."
        hole = {"binding": "=", "number": source, "reference": name}[focus]
    else:
        source = "int(input())" if lesson == "conversion" else str(value)
        output = str(value + extra)
        expr = f"{name} + {extra}"
        if lesson == "conversion":
            instruction = f"Lisez un entier dans `{name}` avec input() sans argument et convertissez la saisie avec int."
            sample = (
                f" La saisie simulée est `{value:04}`."
                if level == "hard"
                else f" La saisie simulée est `{value}`."
            )
            alternatives = [
                f"{name} = input()\nprint(int({name}) + {extra})",
                f"{name} = input()\nprint({extra} + int({name}))",
            ]
        else:
            instruction = f"Donnez à `{name}` la valeur entière `{value}`."
        instruction += f" Dans print, ajoutez `{extra}` à la valeur de la variable avec +."
        distractors = [str(value), str(value) + str(extra), str(extra)]
        wrong = {
            "addition": f"{name} - {extra}",
            "term": f"{name} + {extra + 1}",
            "reference": f"'{name}' + {extra}",
        }.get(focus)
        explanation = f"Le calcul utilise deux entiers. {value} + {extra} donne {output}."
        hole = {"addition": "+", "term": str(extra), "keyboard": "input()", "cast": "int"}.get(
            focus, name
        )
        alternatives.append(f"{name} = {source}\nprint({extra} + {name})")

    code = f"{name} = {source}\nprint({expr})"
    if level == "hard" and lesson == "assignment":
        initial = value + 3
        code = f"{name} = {initial}\n" + code
        instruction = f"Donnez d’abord à `{name}` la valeur `{initial}`. Remplacez-la par l’entier `{value}` avec une seconde affectation. Affichez la valeur finale en utilisant le nom."
        explanation = f"La seconde affectation remplace {initial} par {value}."
        distractors[-1] = str(initial)
    if level == "hard" and lesson == "arithmetic":
        instruction = f"Donnez à `{name}` la valeur `{value}`. Ajoutez `{extra}` à cette variable et réaffectez le total au même nom avant de l’afficher."
        code = f"{name} = {value}\n{name} = {expr}\nprint({name})"
        alternatives = [code.replace(expr, f"{extra} + {name}")]
    starter = options = None
    answer = code
    prompt = "Écrivez deux lignes. " + instruction
    if kind in ("quiz", "read"):
        starter = code
        prompt = "Quelle ligne ce programme affiche-t-il ?"
        answer = output
        if kind == "quiz":
            options = distractors
            answer = (number * 3 + index // 4 + index // 20 + offset) % 4
            options.insert(answer, output)
            if len(set(options)) != 4:
                raise ValueError(f"Ambiguous quiz: {lesson} {number}")
    elif kind == "complete":
        # Replace a single token, never a matching digit inside the initial value.
        before, _, after = code.partition(hole) if hole == "int" else code.rpartition(hole)
        starter = before + "___" + after
        answer = hole
        prompt = f"Remplacez ___ par le fragment manquant pour afficher `{output}`. "
        if lesson in ("conversion", "input"):
            prompt += "Le programme doit fonctionner avec d’autres saisies."
        elif focus == "reference":
            prompt += "Utilisez le nom de la variable."
    elif kind == "debug":
        bad = {
            "keyboard": repr(text if lesson == "input" else str(value)),
            "cast": "input()",
            "number": repr(source),
            "binding": f"{name} == {source}",
        }.get(focus)
        if focus == "binding":
            starter = f"{bad}\nprint({name})"
        elif bad:
            starter = f"{name} = {bad}\nprint({expr})"
        else:
            starter = f"{name} = {source}\nprint({wrong})"
        if level == "hard" and lesson == "assignment":
            starter = f"{name} = {initial}\n" + starter
        if level == "hard" and lesson == "arithmetic":
            starter = code.replace(expr, wrong)
        prompt = "Corrigez le programme et renvoyez les deux lignes. " + instruction
    elif kind == "scenario":
        prompt = (
            "Préparez l’affichage d’un ticket en deux lignes. "
            if lesson in ("strings", "input")
            else f"Le tableau de bord suit le compteur `{name}`. Écrivez deux lignes. "
        ) + instruction

    if code.count("\n") == 2:
        prompt = prompt.replace("deux lignes", "trois lignes")
    key = f"{lesson}-exam-{number:03}" if exam else f"{lesson}-{number:03}"
    if review:
        key = f"{lesson}-review-{focus}-{number}"
    hint = (
        "Suivez la valeur de la variable jusqu’à print."
        if kind in ("read", "quiz")
        else "Vérifiez séparément la première ligne puis le contenu de print."
    )
    return ProgramTask(
        key,
        kind,
        level,
        focus,
        prompt + sample,
        starter,
        options,
        answer,
        output,
        HINTS[focus] + " " + explanation,
        None if exam else [hint, HINTS[focus]],
        None if exam or review else f"{lesson}-{(index ^ 1) + 1:03}",
        (code, *alternatives),
    )


def training_bank(lesson):
    items = {}
    for level, formats in SLOTS:
        for kind in formats:
            focus = FOCI[lesson][(len(items) // 2) % 3]
            for _ in range(2):
                task = build(lesson, len(items) + 1, kind, level, focus)
                items[task.id] = task
    return items


def exam_series(lesson, series):
    levels = ("easy", "medium", "medium", "medium", "hard")
    return [
        build(lesson, 5 * (series - 1) + i + 1, kind, levels[i], FOCI[lesson][i % 3], exam=True)
        for i, kind in enumerate(("quiz", "read", "complete", "debug", "write"))
    ]


def program_grade(task, answer):
    """Check the prescribed two lines structurally. Never evaluate an AST."""
    if task.format == "complete":
        if "\n" in answer:
            return False
        answer = task.starter.replace("___", answer)
    try:
        parsed = ast.parse(answer)
    except SyntaxError:
        return False
    except (ValueError, RecursionError, UnicodeError):
        return None
    for node in ast.walk(parsed):
        if isinstance(node, ast.Call) and not (
            isinstance(node.func, ast.Name) and node.func.id in {"print", "int", "input"}
        ):
            return None
        if not isinstance(
            node,
            (
                ast.Module,
                ast.Assign,
                ast.Name,
                ast.Load,
                ast.Store,
                ast.Constant,
                ast.Expr,
                ast.Call,
                ast.BinOp,
                ast.Add,
                ast.Sub,
                ast.Compare,
                ast.Eq,
            ),
        ):
            return None
    if len(parsed.body) != len({node.lineno for node in parsed.body}):
        return False
    try:
        return any(ast.dump(parsed) == ast.dump(ast.parse(code)) for code in task.solutions)
    except RecursionError:
        return None
