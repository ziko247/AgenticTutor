"""F10: inspect the three introductory exercises without running student code."""

import ast
from dataclasses import dataclass
from typing import Literal

Lesson = Literal["print", "assignment", "arithmetic"]
QUIZ_ANSWERS: dict[Lesson, int] = {"print": 0, "assignment": 1, "arithmetic": 2}


@dataclass(frozen=True)
class Feedback:
    status: Literal["correct", "partial", "incorrect", "unsupported"]
    message: str


def check_answer(lesson: Lesson, code: str) -> Feedback:
    try:
        statements = ast.parse(code).body
    except SyntaxError as error:
        return Feedback(
            "incorrect",
            f"Erreur de syntaxe à la ligne {error.lineno or 1}. "
            "Vérifiez les parenthèses, les guillemets et les espaces en début de ligne.",
        )
    except (ValueError, RecursionError, UnicodeError):
        return Feedback(
            "unsupported", "Simplifiez votre réponse et vérifiez les caractères saisis."
        )

    if not statements:
        return Feedback("incorrect", "Écrivez une instruction Python avant de vérifier.")

    if lesson != "print":
        name = "pages_lues" if lesson == "assignment" else "pages"
        match statements[0]:
            case ast.Assign(targets=[ast.Name(id=target)], value=value):
                if target != name:
                    return Feedback("incorrect", f"Utilisez le nom `{name}` à gauche du signe `=`.")
                if not isinstance(value, ast.Constant) or type(value.value) is not int:
                    return Feedback(
                        "unsupported",
                        "Écrivez directement un nombre entier après le signe `=`, sans guillemets.",
                    )
                if value.value != 12:
                    return Feedback(
                        "incorrect", "Relisez le nombre de pages au départ. Il doit être égal à 12."
                    )
            case _:
                return Feedback(
                    "incorrect", f"Commencez par donner une valeur à `{name}` avec `=`."
                )
        if len(statements) == 1:
            return Feedback(
                "partial",
                "La variable est bien définie. Ajoutez une ligne avec `print` pour afficher le résultat.",
            )
        if statements[0].end_lineno >= statements[1].lineno:
            return Feedback(
                "partial", "Placez l’affichage sur une nouvelle ligne après l’affectation."
            )
        statements = statements[1:]

    match statements:
        case [ast.Expr(value=ast.Call(func=ast.Name(id="print"), args=[arg], keywords=[]))]:
            pass
        case [ast.Expr(value=ast.Constant() | ast.Name())]:
            return Feedback(
                "incorrect", "Utilisez `print` avec des parenthèses pour afficher la valeur."
            )
        case _:
            return Feedback(
                "unsupported",
                "Pour cet exercice, utilisez un seul appel à `print` avec une valeur entre parenthèses, sans autre instruction d’affichage.",
            )

    if lesson == "print":
        if isinstance(arg, ast.Name):
            return Feedback(
                "incorrect", "Python lit un nom de variable. Entourez le message de guillemets."
            )
        if not isinstance(arg, ast.Constant):
            return Feedback(
                "unsupported", "Écrivez directement le texte entre guillemets dans `print`."
            )
        if arg.value != "Bonjour":
            return Feedback(
                "incorrect",
                "Le message attendu est `Bonjour`. Vérifiez la majuscule, les espaces et la ponctuation.",
            )
        return Feedback("correct", "Exact ! Votre instruction affiche `Bonjour`.")

    if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
        return Feedback(
            "partial",
            "Les guillemets font afficher du texte. Retirez-les pour utiliser la variable.",
        )
    if lesson == "assignment":
        if isinstance(arg, ast.Name) and arg.id == name:
            return Feedback(
                "correct", "Exact ! Vous affichez la valeur de `pages_lues`, soit `12`."
            )
        return Feedback(
            "partial", "La première ligne est juste. Utilisez le nom `pages_lues` dans `print`."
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
                "partial", "Vérifiez les deux termes de l’addition. Il faut ajouter 5 à `pages`."
            )
        case _:
            return Feedback(
                "partial", "Placez l’addition dans `print` en utilisant `pages` et le signe `+`."
            )
