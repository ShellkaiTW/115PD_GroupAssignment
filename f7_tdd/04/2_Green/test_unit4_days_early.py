import sys
from pathlib import Path

CURRENT_DIR = Path(__file__).resolve().parent
if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))
if (CURRENT_DIR.parent / "f7").exists() and str(CURRENT_DIR.parent / "f7") not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR.parent / "f7"))

from f7_searcher import calc_days_and_early_classes

def test_cross_days_and_early_morning_count():
    schedule = [
        {"course_id": "CS101", "class_time": ["12", "13", "14"]},
        {"course_id": "GE101", "class_time": ["41", "42"]},
        {"course_id": "PH101", "class_time": ["51", "52", "53"]},
    ]
    assert calc_days_and_early_classes(schedule) == (3, 2)

def test_multiple_courses_on_same_day_counted_as_one_day():
    schedule = [
        {"course_id": "EN101", "class_time": ["11", "12"]},
        {"course_id": "CH101", "class_time": ["16", "17", "18"]},
    ]
    assert calc_days_and_early_classes(schedule) == (1, 1)

def test_afternoon_schedule_has_zero_early_classes():
    schedule = [
        {"course_id": "MS202", "class_time": ["25", "26", "27"]},
        {"course_id": "CS201", "class_time": ["36", "37", "38"]},
    ]
    assert calc_days_and_early_classes(schedule) == (2, 0)

def test_empty_schedule_returns_zero_tuple():
    assert calc_days_and_early_classes([]) == (0, 0)