from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field

from app.api.profile import db, identity
from app.pedagogy.first_programs import Feedback, Lesson, check_answer
from app.repositories.lessons import has_python_lessons

router = APIRouter(prefix="/api/v1/me/lessons")


class Answer(BaseModel):
    model_config = ConfigDict(extra="forbid")
    lesson: Lesson
    code: str = Field(max_length=500)


@router.post("/check")
def check_lesson(
    body: Answer, request: Request, user_id: Annotated[UUID, Depends(identity)]
) -> Feedback:
    if not has_python_lessons(db(request), user_id):
        raise HTTPException(403, "Python level 1 required")
    return check_answer(body.lesson, body.code)
