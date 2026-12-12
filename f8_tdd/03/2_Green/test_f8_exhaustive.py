"""成員 3 的單元測試：使用 _test_support 中的假驗證器，與成員 2 的進度解耦。"""
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

HERE = Path(__file__).resolve().parent
SUPPORT = HERE.parent / "_test_support"
sys.path.insert(0, str(SUPPORT))
sys.path.insert(0, str(HERE))

import f8_exhaustive
from f8_exhaustive import exhaustive_search


def course(code, slot, credits=3, enrolled=0, capacity=30):
    return {
        "course_id": code,
        "name": code,
        "credits": credits,
        "is_required": code == "A",
        "capacity": capacity,
        "enrolled": enrolled,
        "timeslots": [slot],
    }


def limits(required=None, minimum=3, maximum=6, forbidden=None):
    return {
        "required_course_ids": required if required is not None else ["A"],
        "min_credits": minimum,
        "max_credits": maximum,
        "forbidden_timeslots": forbidden if forbidden is not None else [],
    }


def test_finds_exact_feasible_schedules():
    courses = [course("A", (1, "1")), course("B", (2, "1")), course("C", (1, "1"))]
    result = exhaustive_search(courses, limits())
    assert result["feasible_schedules"] == [["A"], ["A", "B"]]
    assert result["feasible_count"] == 2
    assert result["nodes_visited"] == 8
    assert result["timed_out"] is False


def test_no_feasible_schedule_returns_empty_list():
    courses = [course("B", (2, "1")), course("C", (3, "1"))]
    result = exhaustive_search(courses, limits(required=["A"]))
    assert result["feasible_schedules"] == []
    assert result["feasible_count"] == 0
    assert result["nodes_visited"] == 4


def test_empty_candidate_set_still_checks_empty_subset():
    result = exhaustive_search([], limits(required=[], minimum=0, maximum=0))
    assert result["feasible_schedules"] == [[]]
    assert result["nodes_visited"] == 1
    assert result["feasible_count"] == 1


def test_all_subsets_are_checked_without_mutating_inputs():
    courses = [course(str(i), (1, str(i + 1))) for i in range(4)]
    constraints = limits(required=[], minimum=0, maximum=12)
    before = [dict(c) for c in courses]
    result = exhaustive_search(courses, constraints)
    assert result["nodes_visited"] == 2 ** len(courses)
    assert result["feasible_count"] == 2 ** len(courses)
    assert courses == before


def test_timeout_returns_partial_result(monkeypatch):
    # 控制計時器，避免測試依賴電腦執行速度。
    tick = iter([0.0, 0.05, 0.06])
    monkeypatch.setattr(
        f8_exhaustive, "time", SimpleNamespace(perf_counter=lambda: next(tick)), raising=False
    )
    result = exhaustive_search([course("A", (1, "1"))], limits(), timeout_seconds=0.01)
    assert result["timed_out"] is True
    assert result["nodes_visited"] == 0
    assert result["feasible_schedules"] == []
    assert result["feasible_count"] == 0
    assert result["elapsed_time"] >= 0


@pytest.mark.parametrize("invalid_timeout", [0, -1])
def test_nonpositive_timeout_raises_value_error(invalid_timeout):
    with pytest.raises(ValueError):
        exhaustive_search([], limits(required=[], minimum=0, maximum=0), invalid_timeout)


def test_result_keys_and_types():
    result = exhaustive_search([], limits(required=[], minimum=0, maximum=0))
    assert set(result) == {
        "algorithm", "feasible_schedules", "feasible_count",
        "nodes_visited", "elapsed_time", "timed_out",
    }
    assert result["algorithm"] == "exhaustive"
    assert isinstance(result["elapsed_time"], float)
    assert result["elapsed_time"] >= 0
