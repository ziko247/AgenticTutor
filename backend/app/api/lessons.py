from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field

from app.api.profile import db, identity
from app.pedagogy.python_lessons import QUIZ_ANSWERS, Feedback, Lesson, check_answer
from app.repositories.lessons import has_python_lessons, load_progress, save_progress

router = APIRouter(prefix="/api/v1/me/lessons")


class Answer(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    lesson: Lesson
    code: str = Field(max_length=500, pattern=r"^[^\x00]*$")


class Draft(Answer):
    checked: bool
    answer: int | None = Field(ge=0, le=2)
    section: Literal["lesson-title", "explanation", "example", "exercise", "quiz", "next"]
    caret: int = Field(ge=0, le=500)
    revision: int = Field(gt=0, le=9007199254740991)


def lesson_user(request: Request, user_id: Annotated[UUID, Depends(identity)]) -> UUID:
    if not has_python_lessons(db(request), user_id):
        raise HTTPException(403, "Python level 1 required")
    return user_id


LessonUser = Annotated[UUID, Depends(lesson_user)]


@router.post("/check")
def check_lesson(body: Answer, user_id: LessonUser) -> Feedback:
    return check_answer(body.lesson, body.code)


@router.get("/progress")
def get_progress(request: Request, user_id: LessonUser):
    rows = load_progress(db(request), user_id)
    for row in rows:
        row["feedback"] = check_answer(row["lesson"], row["code"]) if row["checked"] else None
    return rows


@router.put("/progress")
def put_progress(body: Draft, request: Request, user_id: LessonUser):
    feedback = check_answer(body.lesson, body.code) if body.checked else None
    passed = (
        feedback is not None
        and feedback.status == "correct"
        and body.answer == QUIZ_ANSWERS[body.lesson]
    )
    completed = save_progress(db(request), user_id, body.model_dump(), passed)
    if completed is None:
        raise HTTPException(409, "Stale lesson draft")
    return {"completed": completed, "feedback": feedback}
