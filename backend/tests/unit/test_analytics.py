from datetime import UTC, datetime, timedelta
from math import log
from pathlib import Path
from runpy import run_path

import pytest

from app.core.config import Settings
from app.pedagogy.analytics import activity
from app.services.tutor import Tutor

RUNNERS = Path(__file__).resolve().parents[3] / "evaluation/runners"


def test_sessions_across_lessons_and_recurring_prerequisite():
    def event(minute, lesson, fingerprint, kind="check"):
        return {
            "lesson": lesson,
            "kind": kind,
            "reason": "missing_input",
            "fingerprint": fingerprint,
            "created_at": datetime(2026, 12, 22, tzinfo=UTC) + timedelta(minutes=minute),
        }

    rows = [
        {"evidence": [event(29, "input", None, "help")]},
        {"evidence": [event(0, "conversion", "a"), event(59, "conversion", "a")]},
    ]
    assert activity([]) == {"sessions": 0, "recent": [], "recurring": []}
    report = activity(rows)
    assert report["sessions"] == 2 and not report["recurring"]
    first = report["recent"][-1]
    assert first["lessons"] == ["conversion", "input"]
    assert first["attempts"] == first["requests"] == 1
    rows[1]["evidence"].extend(event(m, "conversion", "b") for m in [89, 119])
    report = activity(rows)
    assert report["sessions"] == 4 and len(report["recent"]) == 3
    assert report["recurring"] == [{"lesson": "input", "reason": "missing_input", "count": 2}]


def test_scores_and_pre_answer_forecasts():
    runner = run_path(str(RUNNERS / "compare_mastery.py"))
    assert runner["scores"]([True, False], [0.5, 0.5]) == pytest.approx((0.25, log(2)))
    assert runner["scores"]([False], [1])[1] == pytest.approx(-log(1e-6))
    forecasts = list(runner["forecasts"](runner["scenarios"]()))
    assert len(forecasts) == 29
    assert forecasts[0][2:] == (1, 2 / 3)
    assert runner["scores"]([f[0] for f in forecasts], [f[1] for f in forecasts])[
        0
    ] == pytest.approx(0.2902, abs=0.00005)


def test_path_comparison_and_sources_without_generation():
    runner = run_path(str(RUNNERS / "compare_paths.py"))
    decisions = list(runner["replay"]("conversion", runner["TRACES"]["conversion"]))
    assert decisions[0] == ("retry", "prerequisite", "input")
    assert decisions[-1] == ("quiz", "transfer", "conversion")
    audit = run_path(str(RUNNERS / "audit_tutor.py"))["audit"]
    hits, abstentions, outcomes = audit(Tutor(Settings(tutor_enabled=False)))
    assert (hits, abstentions) == (6, 2)
    assert outcomes == {"disabled": 6, "abstained": 2}
