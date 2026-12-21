from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field

from app.api.profile import db, identity
from app.pedagogy.adaptation import assistance, grade, recommend, success_window
from app.pedagogy.mastery import profile, summarize
from app.pedagogy.python_lessons import (
    QUIZ_ANSWERS,
    Feedback,
    Lesson,
    check_answer,
    code_fingerprint,
)
from app.repositories.lessons import has_python_lessons, load_evidence, load_progress, save_progress
from app.repositories.tutor import load_context, record_practice

router = APIRouter(prefix="/api/v1/me/lessons")


class Answer(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    lesson: Lesson
    code: str = Field(max_length=500, pattern=r"^[^\x00]*$")


class Draft(Answer):
    submit: bool = False
    solution: bool = False
    quiz: bool = False
    response_ms: int | None = Field(default=None, ge=0, le=3600000)
    checked: bool
    answer: int | None = Field(ge=0, le=2)
    section: Literal["lesson-title", "explanation", "example", "exercise", "quiz", "next"]
    caret: int = Field(ge=0, le=500)
    revision: int = Field(gt=0, le=9007199254740991)


class PracticeRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, str_strip_whitespace=True)
    lesson: Lesson
    revision: int = Field(gt=0, le=9007199254740991)
    item: str = Field(max_length=40)
    answer: str = Field(min_length=1, max_length=80)
    response_ms: int | None = Field(default=None, ge=0, le=3600000)


class HelpRequest(BaseModel):
    lesson: Lesson | Literal["introduction"] = "conversion"
    model_config = ConfigDict(extra="forbid", strict=True, str_strip_whitespace=True)
    revision: int = Field(gt=0, le=9007199254740991)
    action: Literal["hint", "example", "explain"]
    question: str = Field(default="", max_length=300, pattern=r"^[^\x00-\x08\x0b-\x1f]*$")


def lesson_user(request: Request, user_id: Annotated[UUID, Depends(identity)]) -> UUID:
    if not has_python_lessons(db(request), user_id):
        raise HTTPException(403, "Python level 1 required")
    return user_id


LessonUser = Annotated[UUID, Depends(lesson_user)]


@router.post("/practice")
def practice(body: PracticeRequest, request: Request, user_id: LessonUser):
    database = db(request)
    row = load_context(database, user_id, body.revision, body.lesson)
    events = row["events"] if row else []
    task = recommend(row, events) if row else None
    if not task or task.get("item") != body.item:
        raise HTTPException(409, "Practice changed")
    correct = grade(body.item, body.answer)
    start = (
        success_window(events)[0]
        if task["mode"] == "transfer"
        else next(e["id"] for e in events if e["kind"] == "check")
    )
    assisted = any(assistance(e) and e["id"] > start for e in events)
    event = {
        **body.model_dump(exclude={"answer"}),
        "reason": "assisted" if assisted else "unassisted",
        "action": task["mode"],
        "outcome": "correct" if correct else "incorrect",
    }
    saved = record_practice(database, user_id, event)
    if not saved:
        raise HTTPException(409, "Practice changed")
    return {
        "correct": correct,
        "mastery": summarize(body.lesson, load_evidence(database, user_id, body.lesson)),
        "practice": recommend(row, [{"kind": "practice", "id": saved[0], **event}, *events]),
    }


@router.post("/tutor")
@router.post("/conversion/tutor", include_in_schema=False)
def tutor(body: HelpRequest, request: Request, user_id: LessonUser):
    response = request.app.state.tutor.help(
        db(request), user_id, body.revision, body.question, body.action, body.lesson
    )
    if response is None:
        raise HTTPException(409, "Lesson changed")
    return response


@router.post("/check")
def check_lesson(body: Answer, user_id: LessonUser) -> Feedback:
    return check_answer(body.lesson, body.code)


@router.get("/progress")
def get_progress(request: Request, user_id: LessonUser):
    database = db(request)
    rows = load_progress(database, user_id)
    events = load_evidence(database, user_id) if rows else []
    for row in rows:
        row["mastery"] = summarize(
            row["lesson"], (e for e in events if e["lesson"] == row["lesson"])
        )
        row["practice"] = recommend(row, row.pop("events"))
        row["feedback"] = check_answer(row["lesson"], row["code"]) if row["checked"] else None
    return rows


@router.get("/mastery")
def get_mastery(request: Request, user_id: LessonUser):
    rows = get_progress(request, user_id)
    completed = {r["lesson"] for r in rows if r["completed"]}
    pending = {r["lesson"] for r in rows if r["practice"] and r["practice"].get("item")}
    return {
        **profile({r["lesson"]: r["mastery"] for r in rows}, completed, pending),
        "progress": [{key: r[key] for key in ("lesson", "section", "completed")} for r in rows],
    }


@router.put("/progress")
def put_progress(body: Draft, request: Request, user_id: LessonUser):
    if body.submit and not body.checked:
        raise HTTPException(422, "Verification required")
    feedback = check_answer(body.lesson, body.code) if body.checked else None
    passed = (
        feedback is not None
        and feedback.status == "correct"
        and body.answer == QUIZ_ANSWERS[body.lesson]
    )
    draft = body.model_dump(exclude={"submit", "solution", "quiz"})
    draft["events"] = []
    if body.solution:
        draft["events"].append(("solution", "opened"))
    if body.submit and feedback:
        draft["events"].append(("check", feedback.reason or feedback.status))
        draft["fingerprint"] = code_fingerprint(body.code)
    if body.quiz and body.answer is not None:
        draft["events"].append(
            ("quiz", "correct" if body.answer == QUIZ_ANSWERS[body.lesson] else "incorrect")
        )
    saved = save_progress(db(request), user_id, draft, passed)
    if saved is None:
        raise HTTPException(409, "Stale lesson draft")
    return {
        "completed": saved["completed"],
        "mastery": summarize(body.lesson, load_evidence(db(request), user_id, body.lesson))
        if draft["events"]
        else None,
        "feedback": feedback,
        "practice": recommend(draft, saved["events"]),
    }
