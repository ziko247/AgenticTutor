"""F10: check introductory Python exercises without running student code."""

import ast
import hashlib
from dataclasses import dataclass
from typing import Literal

Lesson = Literal["print", "assignment", "arithmetic", "strings", "input", "conversion"]
QUIZ_ANSWERS: dict[Lesson, int] = {
    "print": 0,
    "assignment": 1,
    "arithmetic": 2,
    "strings": 1,
    "input": 2,
    "conversion": 0,
}


@dataclass(frozen=True)
class Feedback:
    status: Literal["correct", "partial", "incorrect", "unsupported"]
    message: str
    reason: str | None = None


def code_fingerprint(code: str) -> str:
    try:
        normalized = ast.dump(ast.parse(code))
    except (SyntaxError, ValueError, RecursionError, UnicodeError):
        normalized = code.strip()
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def check_answer(lesson: Lesson, code: str) -> Feedback:
    try:
        statements = ast.parse(code).body
    except SyntaxError as error:
        return Feedback(
            "incorrect",
            f"Erreur de syntaxe à la ligne {error.lineno or 1}. "
            "Vérifiez les parenthèses, les guillemets et les espaces en début de ligne.",
            "syntax",
        )
    except (ValueError, RecursionError, UnicodeError):
        return Feedback(
            "unsupported", "Simplifiez votre réponse et vérifiez les caractères saisis."
        )

    if not statements:
        return Feedback("incorrect", "Écrivez une instruction Python avant de vérifier.")

    if lesson in ("strings", "input", "conversion"):
        return check_interaction(lesson, statements)

    if lesson != "print":
        name = "pages_lues" if lesson == "assignment" else "pages"
        match statements[0]:
            case ast.Assign(targets=[ast.Name(id=target)], value=value):
                if target != name:
                    return Feedback(
                        "incorrect",
                        f"Utilisez le nom `{name}` à gauche du signe `=`.",
                        "assignment",
                    )
                if not isinstance(value, ast.Constant) or type(value.value) is not int:
                    return Feedback(
                        "unsupported",
                        "Écrivez directement un nombre entier après le signe `=`, sans guillemets.",
                    )
                if value.value != 12:
                    return Feedback(
                        "incorrect",
                        "Relisez le nombre de pages au départ. Il doit être égal à 12.",
                        "initial_value",
                    )
            case _:
                return Feedback(
                    "incorrect",
                    f"Commencez par donner une valeur à `{name}` avec `=`.",
                    "assignment",
                )
        if len(statements) == 1:
            return Feedback(
                "partial",
                "La variable est bien définie. Ajoutez une ligne avec `print` pour afficher le résultat.",
                "missing_print",
            )
        if statements[0].end_lineno >= statements[1].lineno:
            return Feedback(
                "partial",
                "Placez l’affichage sur une nouvelle ligne après l’affectation.",
                "line_break",
            )
        statements = statements[1:]

    match statements:
        case [ast.Expr(value=ast.Call(func=ast.Name(id="print"), args=[arg], keywords=[]))]:
            pass
        case [ast.Expr(value=ast.Constant() | ast.Name())]:
            return Feedback(
                "incorrect",
                "Utilisez `print` avec des parenthèses pour afficher la valeur.",
                "missing_print",
            )
        case _:
            return Feedback(
                "unsupported",
                "Pour cet exercice, utilisez un seul appel à `print` avec une valeur entre parenthèses, sans autre instruction d’affichage.",
            )

    if lesson == "print":
        if isinstance(arg, ast.Name):
            return Feedback(
                "incorrect",
                "Python lit un nom de variable. Entourez le message de guillemets.",
                "missing_quotes",
            )
        if not isinstance(arg, ast.Constant):
            return Feedback(
                "unsupported", "Écrivez directement le texte entre guillemets dans `print`."
            )
        if arg.value != "Bonjour":
            return Feedback(
                "incorrect",
                "Le message attendu est `Bonjour`. Vérifiez la majuscule, les espaces et la ponctuation.",
                "literal",
            )
        return Feedback("correct", "Exact ! Votre instruction affiche `Bonjour`.")

    if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
        return Feedback(
            "partial",
            "Les guillemets font afficher du texte. Retirez-les pour utiliser la variable.",
            "quoted_name",
        )
    if lesson == "assignment":
        if isinstance(arg, ast.Name) and arg.id == name:
            return Feedback(
                "correct", "Exact ! Vous affichez la valeur de `pages_lues`, soit `12`."
            )
        return Feedback(
            "partial",
            "La première ligne est juste. Utilisez le nom `pages_lues` dans `print`.",
            "variable",
        )

    match arg:
        case ast.BinOp(left=left, op=ast.Add(), right=right):
            if isinstance(right, ast.Name):
                left, right = right, left
            if (
                isinstance(left, ast.Name)
                and left.id == name
                and isinstance(right, ast.Constant)
                and type(right.value) is int
                and right.value == 5
            ):
                return Feedback(
                    "correct", "Exact ! La somme vaut `17` et `pages` vaut toujours `12`."
                )
            return Feedback(
                "partial",
                "Vérifiez les deux termes de l’addition. Il faut ajouter 5 à `pages`.",
                "operands",
            )
        case _:
            return Feedback(
                "partial",
                "Placez l’addition dans `print` en utilisant `pages` et le signe `+`.",
                "addition",
            )


def is_input(node: ast.expr) -> bool:
    match node:
        case ast.Call(func=ast.Name(id="input"), args=[], keywords=[]):
            return True
        case _:
            return False


def check_interaction(lesson: Lesson, statements: list[ast.stmt]) -> Feedback:
    name = {"strings": "ville", "input": "prenom", "conversion": "places"}[lesson]
    match statements[0]:
        case ast.Assign(targets=[ast.Name(id=target)], value=value) if target == name:
            pass
        case _:
            return Feedback(
                "incorrect", f"Commencez par affecter une valeur à `{name}` avec `=`.", "assignment"
            )

    converted = False
    if lesson == "strings":
        if not isinstance(value, ast.Constant) or value.value != "Rabat":
            return Feedback(
                "incorrect", 'Écrivez `"Rabat"` entre guillemets, avec un R majuscule.', "literal"
            )
    else:
        if lesson == "conversion":
            match value:
                case ast.Call(func=ast.Name(id="int"), args=[inner], keywords=[]):
                    converted = True
                    value = inner
        if not is_input(value):
            return Feedback(
                "incorrect",
                "Lisez la réponse avec `input()`, sans argument. La saisie doit pouvoir changer.",
                "missing_input",
            )

    if len(statements) == 1 or statements[0].end_lineno == statements[1].lineno:
        return Feedback(
            "partial", "Ajoutez une ligne avec `print` pour afficher le résultat.", "missing_print"
        )
    match statements[1:]:
        case [ast.Expr(value=ast.Call(func=ast.Name(id="print"), args=[arg], keywords=[]))]:
            pass
        case _:
            return Feedback(
                "unsupported",
                "Utilisez une affectation puis un seul appel à `print` avec une expression.",
            )

    if not isinstance(arg, ast.BinOp) or not isinstance(arg.op, ast.Add):
        return Feedback(
            "partial", f"Dans `print`, utilisez le signe `+` et la variable `{name}`.", "addition"
        )
    left, right = arg.left, arg.right
    if lesson == "conversion":
        if isinstance(left, ast.Constant):
            left, right = right, left
        if not isinstance(right, ast.Constant) or type(right.value) is not int or right.value != 2:
            return Feedback("partial", "Ajoutez le nombre `2` sans guillemets.", "integer_operand")
        match left:
            case ast.Call(func=ast.Name(id="int"), args=[inner], keywords=[]):
                converted = True
                left = inner
        if not isinstance(left, ast.Name) or left.id != name:
            return Feedback("partial", "Calculez le total avec la variable `places`.", "variable")
        if not converted:
            return Feedback(
                "partial",
                "`input()` renvoie du texte. Utilisez `int` avant d’ajouter un nombre.",
                "missing_conversion",
            )
        return Feedback("correct", "Exact ! Avec une saisie de `5`, le total est `7`.")

    prefix = "Cap sur " if lesson == "strings" else "Bonjour "
    if not isinstance(right, ast.Name) or right.id != name:
        return Feedback(
            "partial", f"Après le signe `+`, écrivez `{name}` sans guillemets.", "variable"
        )
    if not isinstance(left, ast.Constant) or left.value != prefix:
        return Feedback(
            "partial",
            f'Vérifiez le début du message. Écrivez `"{prefix}"` avec un espace avant le dernier guillemet.',
            "prefix",
        )
    if lesson == "strings":
        return Feedback("correct", "Exact ! Les deux chaînes forment `Cap sur Rabat`.")
    return Feedback("correct", "Exact ! Le message reprend le prénom saisi.")
