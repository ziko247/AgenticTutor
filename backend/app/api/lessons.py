from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field

from app.api.profile import db, identity
from app.orchestration import lesson
from app.orchestration.level_test import advance
from app.orchestration.training import ask_structured, train
from app.pedagogy.advanced import LESSONS, AdvancedLesson, IntermediateLesson
from app.pedagogy.python_lessons import Feedback, Lesson, check_answer
from app.pedagogy.training import Submission
from app.repositories.lessons import can_access, has_python_lessons, load_advanced_progress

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
    lesson: Lesson | IntermediateLesson | AdvancedLesson | Literal["introduction"] = "conversion"
    model_config = ConfigDict(extra="forbid", strict=True, str_strip_whitespace=True)
    revision: int = Field(gt=0, le=9007199254740991)
    action: Literal["hint", "example", "explain"]
    question: str = Field(default="", max_length=300, pattern=r"^[^\x00-\x08\x0b-\x1f]*$")


def lesson_user(request: Request, user_id: Annotated[UUID, Depends(identity)]) -> UUID:
    if not has_python_lessons(db(request), user_id):
        raise HTTPException(403, "Python level 1 required")
    return user_id


LessonUser = Annotated[UUID, Depends(lesson_user)]


def require_access(request, user_id, target, assistance=False):
    if not can_access(db(request), user_id, target, assistance=assistance):
        raise HTTPException(403, "Lesson locked or assessment in progress")


@router.post("/practice")
def practice(body: PracticeRequest, request: Request, user_id: LessonUser):
    require_access(request, user_id, body.lesson, True)
    result = lesson.practice(db(request), user_id, body)
    if result is None:
        raise HTTPException(409, "Practice changed")
    return result


class TrainingRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    lesson: Lesson | AdvancedLesson | IntermediateLesson = "print"
    submission: Submission | None = None
    start: int | None = Field(default=None, strict=True, gt=0)


def require_advanced(request, user_id, level):
    if not has_python_lessons(db(request), user_id, level):
        raise HTTPException(403, f"Python level {level} required")


@router.get("/advanced")
def advanced_progress(
    request: Request, user_id: Annotated[UUID, Depends(identity)], level: int = 3
):
    if level not in (2, 3):
        raise HTTPException(422, "Invalid level")
    require_advanced(request, user_id, level)
    return load_advanced_progress(db(request), user_id, level)


@router.post("/training")
def training(body: TrainingRequest, request: Request, user_id: Annotated[UUID, Depends(identity)]):
    if body.lesson in LESSONS:
        require_advanced(request, user_id, LESSONS[body.lesson])
    else:
        lesson_user(request, user_id)
    require_access(request, user_id, body.lesson)
    result = train(db(request), user_id, body.submission, body.start, body.lesson)
    if result is None:
        raise HTTPException(409, "Training changed")
    return result


def require_tutor_access(request, user_id, target):
    if target in LESSONS:
        require_advanced(request, user_id, LESSONS[target])
    else:
        lesson_user(request, user_id)
    require_access(request, user_id, target, True)


@router.post("/tutor")
@router.post("/conversion/tutor", include_in_schema=False)
def tutor(body: HelpRequest, request: Request, user_id: Annotated[UUID, Depends(identity)]):
    require_tutor_access(request, user_id, body.lesson)
    ask = ask_structured if body.lesson in LESSONS else lesson.ask
    response = ask(db(request), user_id, body, request.app.state.tutor)
    # Another tab can start an assessment while the model is responding.
    require_tutor_access(request, user_id, body.lesson)
    if response is None:
        raise HTTPException(409, "Lesson changed")
    return response


@router.post("/check")
def check_lesson(body: Answer, request: Request, user_id: LessonUser) -> Feedback:
    require_access(request, user_id, body.lesson, True)
    return check_answer(body.lesson, body.code)


@router.get("/progress")
def get_progress(request: Request, user_id: LessonUser):
    return lesson.progress(db(request), user_id)


@router.get("/mastery")
def get_mastery(request: Request, user_id: LessonUser):
    return lesson.overview(db(request), user_id)


@router.put("/progress")
def put_progress(body: Draft, request: Request, user_id: LessonUser):
    require_access(request, user_id, body.lesson, body.submit or body.quiz or body.solution)
    if body.submit and not body.checked:
        raise HTTPException(422, "Verification required")
    result = lesson.submit(db(request), user_id, body)
    if result is None:
        raise HTTPException(409, "Stale lesson draft")
    return result


class LevelTestRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, str_strip_whitespace=True)
    level: int = Field(ge=1, le=3)
    action: Literal["read", "start", "answer"] = "read"
    series: int | None = Field(default=None, ge=1)
    position: int | None = Field(default=None, ge=1, le=10)
    answer: str | None = Field(default=None, min_length=1, max_length=100, pattern=r"^[^\x00]*$")


@router.post("/level-test")
def level_test(
    body: LevelTestRequest, request: Request, user_id: Annotated[UUID, Depends(identity)]
):
    try:
        state = advance(db(request), user_id, body)
    except PermissionError as exc:
        raise HTTPException(403, "Level unavailable") from exc
    if state is None:
        raise HTTPException(409, "Level test locked or changed")
    return state
