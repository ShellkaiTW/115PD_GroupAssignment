import sys
from pathlib import Path

CURRENT_DIR = Path(__file__).resolve().parent
if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))
if (CURRENT_DIR.parent / "f7").exists() and str(CURRENT_DIR.parent / "f7") not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR.parent / "f7"))

from f7_validator_refactoring import check_time_conflicts

def test_no_overlap_and_no_forbidden_slots_returns_true():
    """合法測試：課程時段互不重疊，且皆未踩到禁止上課時段 -> 回傳 True"""
    schedule = [
        {"course_id": "CS101", "class_time": ["12", "13", "14"]},
        {"course_id": "MS101", "class_time": ["22", "23", "24"]},
        {"course_id": "EE101", "class_time": ["34", "35"]},
    ]
    unavailable = ["11", "41", "5a"]
    assert check_time_conflicts(schedule, unavailable) is True


def test_overlapping_courses_returns_false():
    """違規測試 1（重疊衝堂）：兩門課在星期一第 4 節 ('14') 重疊 -> 回傳 False"""
    schedule = [
        {"course_id": "CS101", "class_time": ["12", "13", "14"]},
        {"course_id": "PHY01", "class_time": ["14", "15"]},
    ]
    assert check_time_conflicts(schedule, unavailable_times=[]) is False


def test_hitting_unavailable_time_returns_false():
    """違規測試 2（踩禁止時段）：課程排在禁止上課時段 '41' -> 回傳 False"""
    schedule = [
        {"course_id": "CS101", "class_time": ["12", "13", "14"]},
        {"course_id": "GE101", "class_time": ["41", "42"]},
    ]
    unavailable = ["41", "42"]
    assert check_time_conflicts(schedule, unavailable) is False


def test_case_insensitive_evening_slot_conflict_returns_false():
    """邊界測試：夜間節次大小寫 ('5A' 與 '5a') 亦應視為同一時段衝突 -> 回傳 False"""
    schedule = [
        {"course_id": "EV101", "class_time": ["5A", "5B"]},
    ]
    unavailable = ["5a"]
    assert check_time_conflicts(schedule, unavailable) is False
