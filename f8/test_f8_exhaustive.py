"""使用成員 2 正式 f8_validator.py 的整合測試，請在專案根目錄執行。"""
import sys
from pathlib import Path
import pytest

F8_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(F8_DIR))
from f8_exhaustive import exhaustive_search


def make_course(course_id, slot, *, required=False, credits=3):
    return {
        "course_id": course_id,
        "name": course_id,
        "credits": credits,
        "is_required": required,
        "capacity": 30,
        "enrolled": 0,
        "timeslots": [slot],
    }


def test_real_validator_and_exhaustive_search():
    courses = [
        make_course("A", (1, "1"), required=True),
        make_course("B", (2, "1")),
        make_course("C", (1, "1")),
    ]
    conditions = {
        "required_course_ids": ["A"],
        "min_credits": 3,
        "max_credits": 6,
        "forbidden_timeslots": [],
    }
    result = exhaustive_search(courses, conditions)
    assert result["feasible_schedules"] == [["A"], ["A", "B"]]
    assert result["feasible_count"] == 2
    assert result["nodes_visited"] == 8
    assert result["timed_out"] is False


@pytest.mark.parametrize("size", [8, 12, 16])
def test_nodes_for_dataset_sizes(size):
    # 8/12/16 門課，窮舉需檢查 2^n 種組合；額滿也算被檢查的組合。
    courses = [make_course(f"C{i:02}", (1 + i // 12, str(i % 9 + 1))) for i in range(size)]
    conditions = {"required_course_ids": [], "min_credits": 0,
                  "max_credits": 100, "forbidden_timeslots": []}
    result = exhaustive_search(courses, conditions, timeout_seconds=30.0)
    assert result["nodes_visited"] == 2 ** size
    assert not result["timed_out"]
