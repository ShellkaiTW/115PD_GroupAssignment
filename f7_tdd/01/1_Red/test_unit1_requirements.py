import sys
from pathlib import Path

# 支援單獨於個人 TDD 資料夾或專案根目錄執行 pytest
CURRENT_DIR = Path(__file__).resolve().parent
if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))
if (CURRENT_DIR.parent / "f7").exists() and str(CURRENT_DIR.parent / "f7") not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR.parent / "f7"))

from f7_validator import check_basic_requirements


# =========================================================
# 單元 1：修課與學分限制檢查
# 驗證：必修全數納入、總學分介於上下限、排除額滿課程
# =========================================================

def _sample_courses():
    return {
        "CS101": {
            "course_id": "CS101",
            "course_name": "Python程式設計",
            "credits": 3,
            "member_limit": 50,
            "enrolled": 30,
            "class_time": ["12", "13", "14"],
            "is_required": 1,
        },
        "MA101": {
            "course_id": "MA101",
            "course_name": "工程數學",
            "credits": 3,
            "member_limit": 60,
            "enrolled": 45,
            "class_time": ["46", "47", "48"],
            "is_required": 1,
        },
        "EE101": {
            "course_id": "EE101",
            "course_name": "基本電學",
            "credits": 3,
            "member_limit": 50,
            "enrolled": 20,
            "class_time": ["34", "35"],
            "is_required": 0,
        },
        "FULL01": {
            "course_id": "FULL01",
            "course_name": "熱門AI選修",
            "credits": 3,
            "member_limit": 40,
            "enrolled": 40,  # 已額滿
            "class_time": ["22", "23", "24"],
            "is_required": 0,
        },
    }


def test_valid_schedule_meets_all_basic_requirements():
    """合法課表：包含全部必修、學分介於 6~12 之間、且無額滿課程 -> 回傳 True"""
    c = _sample_courses()
    schedule = [c["CS101"], c["MA101"], c["EE101"]]  # 總學分 9
    assert check_basic_requirements(
        schedule=schedule,
        required_ids=["CS101", "MA101"],
        credits_min=6,
        credits_max=12,
    ) is True


def test_missing_required_course_returns_false():
    """違規測試 1：漏掉必修課 MA101 -> 回傳 False"""
    c = _sample_courses()
    schedule = [c["CS101"], c["EE101"]]  # 總學分 6，但缺少必修 MA101
    assert check_basic_requirements(
        schedule=schedule,
        required_ids=["CS101", "MA101"],
        credits_min=6,
        credits_max=12,
    ) is False


def test_total_credits_below_minimum_returns_false():
    """違規測試 2：總學分低於學分下限 -> 回傳 False"""
    c = _sample_courses()
    schedule = [c["CS101"], c["MA101"]]  # 總學分 6，低於下限 9
    assert check_basic_requirements(
        schedule=schedule,
        required_ids=["CS101", "MA101"],
        credits_min=9,
        credits_max=15,
    ) is False


def test_total_credits_above_maximum_returns_false():
    """違規測試 3：總學分超過學分上限 -> 回傳 False"""
    c = _sample_courses()
    schedule = [c["CS101"], c["MA101"], c["EE101"]]  # 總學分 9，高於上限 8
    assert check_basic_requirements(
        schedule=schedule,
        required_ids=["CS101", "MA101"],
        credits_min=6,
        credits_max=8,
    ) is False


def test_schedule_with_full_course_returns_false():
    """違規測試 4：包含已額滿課程 (enrolled >= member_limit) -> 回傳 False"""
    c = _sample_courses()
    schedule = [c["CS101"], c["MA101"], c["FULL01"]]  # FULL01 已額滿 (40/40)
    assert check_basic_requirements(
        schedule=schedule,
        required_ids=["CS101", "MA101"],
        credits_min=6,
        credits_max=12,
    ) is False
