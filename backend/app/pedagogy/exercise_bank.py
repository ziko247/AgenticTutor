"""F08–F10, F14. Authoring contract for the print pilot, never a student API payload."""

import ast
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

Text = Annotated[str, Field(min_length=1, pattern=r"\S")]
Difficulty = Literal["easy", "medium", "hard"]
Format = Literal["quiz", "read", "complete", "debug", "write", "scenario"]
Focus = Literal["call", "delimiters", "exact", "spacing", "literal", "inner"]


class Record(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class Source(Record):
    author: Text
    origin: Literal["original"]
    license: Text
    reference: Text


def printed_text(code: str) -> str | None:
    """Read one literal print without running code. None means outside the reference grammar."""
    try:
        body = ast.parse(code).body
    except (SyntaxError, ValueError, RecursionError):
        return None
    match body:
        case [
            ast.Expr(
                value=ast.Call(
                    func=ast.Name(id="print"), args=[ast.Constant(value=str(text))], keywords=[]
                )
            )
        ]:
            return text
    return None


class Exercise(Record):
    id: str = Field(pattern=r"^print-(exam-)?[0-9]{3}$")
    format: Format
    difficulty: Difficulty
    focus: Focus
    seconds: int = Field(gt=0)
    prompt: Text
    starter: Text | None = None
    options: list[Text] | None = Field(default=None, min_length=4, max_length=4)
    hints: list[Text] | None = Field(default=None, min_length=2, max_length=2)
    output: Text
    answer: int | Text
    explanation: Text
    equivalent: Text | None = None

    @model_validator(mode="after")
    def check_reference(self):
        predicts_output = self.format == "read" or (self.format == "quiz" and self.starter)
        if not predicts_output and f"`{self.output}`" not in self.prompt:
            raise ValueError("La consigne doit indiquer la cible exacte entre accents graves")
        if self.format == "quiz":
            self.check_choices()
            return self
        if self.options is not None or not isinstance(self.answer, str):
            raise ValueError("Une réponse textuelle sans choix est attendue")
        if (self.format in {"complete", "debug", "read"}) != bool(self.starter):
            raise ValueError("Programme de départ absent ou superflu")
        if self.format == "read":
            if self.answer != self.output or printed_text(self.starter) != self.output:
                raise ValueError("Sortie de lecture incohérente")
            return self
        solution = self.answer
        if self.format == "complete":
            if self.starter.count("___") != 1:
                raise ValueError("Il faut exactement un trou")
            solution = self.starter.replace("___", self.answer)
        if self.format == "debug" and printed_text(self.starter) == self.output:
            raise ValueError("Le programme à corriger est déjà juste")
        if printed_text(solution) != self.output:
            raise ValueError("La solution ne produit pas le texte demandé")
        return self

    def check_choices(self):
        if not self.options or len(set(self.options)) != 4 or type(self.answer) is not int:
            raise ValueError("Quatre choix distincts et un indice entier sont obligatoires")
        if self.starter:
            if printed_text(self.starter) != self.output:
                raise ValueError("Sortie du QCM incohérente")
            outputs = self.options
        else:
            outputs = [printed_text(code) for code in self.options]
        valid = [i for i, result in enumerate(outputs) if result == self.output]
        if valid != [self.answer]:
            raise ValueError("La réponse déclarée doit être le seul choix correct")


class PrintBank(Record):
    version: int = Field(ge=1)
    lesson: Literal["print"]
    language: Literal["python"]
    level: Literal[1]
    locale: Literal["fr"]
    prerequisites: list[Text] = Field(max_length=0)
    purpose: Literal["training", "assessment"]
    review: Literal["pending", "pilot", "rejected", "approved"]
    source: Source
    items: list[Exercise] = Field(min_length=1)

    @model_validator(mode="after")
    def check_items(self):
        index = {item.id: item for item in self.items}
        if len(index) != len(self.items):
            raise ValueError("Identifiant dupliqué")
        for item in self.items:
            exam = self.purpose == "assessment"
            if item.id.startswith("print-exam-") != exam:
                raise ValueError(f"{item.id} appartient à un autre lot")
            if exam:
                if item.hints or item.equivalent:
                    raise ValueError(f"{item.id} : aucune aide en évaluation")
                continue
            if not item.hints or len(set(item.hints)) != 2:
                raise ValueError(f"{item.id} : deux indices distincts requis")
            other = index.get(item.equivalent)
            if (
                other is None
                or other is item
                or other.focus != item.focus
                or other.difficulty != item.difficulty
            ):
                raise ValueError(f"{item.id} : variante absente ou hors objectif")
        return self
