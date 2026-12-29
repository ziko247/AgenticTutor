"""Offline regression checks for the first Python lesson. No learner data."""

import json

import pytest
from pydantic import ValidationError

from app.pedagogy.exercise_bank import PrintBank, printed_text
from tools.review_print import ASSESSMENT, TRAINING, check_lots, review_sheet


def load(path):
    return PrintBank.model_validate_json(path.read_bytes())


def test_pilot_banks():
    training, assessment = load(TRAINING), load(ASSESSMENT)
    check_lots(training, assessment)
    assert len(training.items) >= 50
    assert len(assessment.items) == 10
    sheet = "\n".join(review_sheet(training, assessment))
    assert sheet.count("#### print-") == len(training.items) + len(assessment.items)
    assert "### Série A" in sheet and "### Série B" in sheet
    assert " 12 \n```" in sheet  # Spaces in a gap are significant.


@pytest.mark.parametrize(
    ("index", "changes"),
    [
        (0, {"id": "print-002"}),
        (0, {"options": ["Olive", "Olive", "olive", "OLIVE"]}),
        (0, {"options": ["olive", "Olive", "O"]}),
        (0, {"answer": 3}),
        (0, {"answer": True}),
        (1, {"options": ["print('Départ')", "1", "2", 'print("Départ")']}),
        (0, {"equivalent": "print-exam-001"}),
        (0, {"equivalent": "print-001"}),
        (0, {"equivalent": "print-002"}),
        (0, {"equivalent": "print-033"}),
        (0, {"hints": ["Indice", "Indice"]}),
        (0, {"hints": None}),
        (0, {"difficulty": "unrated"}),
        (0, {"seconds": 0}),
        (0, {"explanation": "  "}),
        (0, {"unexpected": "secret"}),
        (10, {"answer": "soleil"}),
        (20, {"starter": "___(___)"}),
        (24, {"answer": "12"}),
        (28, {"starter": "print('Bravo')"}),
        (36, {"answer": "print('Autre')"}),
        (36, {"prompt": "Affichez `Autre`."}),
    ],
)
def test_reject_bad_training_item(index, changes):
    data = json.loads(TRAINING.read_bytes())
    data["items"][index].update(changes)
    with pytest.raises(ValidationError):
        PrintBank.model_validate(data)


@pytest.mark.parametrize("extra", [{"hints": ["A", "B"]}, {"equivalent": "print-001"}])
def test_no_exam_assistance(extra):
    data = json.loads(ASSESSMENT.read_bytes())
    data["items"][0].update(extra)
    with pytest.raises(ValidationError):
        PrintBank.model_validate(data)


def test_no_reused_training_item():
    data = json.loads(ASSESSMENT.read_bytes())
    training = load(TRAINING)
    data["items"][0] = training.items[0].model_dump(exclude={"hints", "equivalent"})
    data["items"][0]["id"] = "print-exam-001"
    with pytest.raises(ValueError, match="déjà utilisée"):
        check_lots(training, PrintBank.model_validate(data))


def test_check_balance():
    training, assessment = load(TRAINING), load(ASSESSMENT)
    assessment.items[-1].difficulty = "easy"
    with pytest.raises(ValueError, match="compétence"):
        check_lots(training, assessment)
    training.items[0].difficulty = "hard"
    with pytest.raises(ValueError, match="Quota"):
        check_lots(training, assessment)


@pytest.mark.parametrize(
    "source",
    ["print(x)", "print('ok', end='')", "print(input())", "print('ok'); exit()", "print("],
)
def test_no_execution_of_expressions(source):
    assert printed_text(source) is None


def test_exact_literal():
    assert printed_text('print("A  B")') == printed_text("print('A  B')") == "A  B"
