import sys
from pathlib import Path
import pytest

CURRENT_DIR = Path(__file__).resolve().parent
if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))
if (CURRENT_DIR.parent / "f7").exists() and str(CURRENT_DIR.parent / "f7") not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR.parent / "f7"))

from f7_scorer import calc_gaps_and_preference_ratio


# =========================================================
# 單元 5：空堂數與偏好比例計算
# 驗證：輸入單一課表，回傳 (總空堂節數, 偏好課程學分比例)
# =========================================================

def test_consecutive_classes_have_zero_gaps():
    """連續課測試：週二第 2,3,4 節接著第 5,6,7 節連續上課，空堂數應為 0"""
    schedule = [
        {"course_id": "MS101", "credits": 3, "class_time": ["22", "23", "24"]},
        {"course_id": "MS202", "credits": 3, "class_time": ["25", "26", "27"]},
    ]
    gaps, pref_ratio = calc_gaps_and_preference_ratio(schedule, preferred_ids=["MS202"])
    assert gaps == 0
    assert pref_ratio == pytest.approx(0.5)


def test_two_empty_periods_between_classes():
    """中間空兩節測試：週一第 2,3 節與第 6,7 節，中間空第 4,5 兩節 -> 空堂數為 2"""
    schedule = [
        {"course_id": "C1", "credits": 2, "class_time": ["12", "13"]},
        {"course_id": "C2", "credits": 2, "class_time": ["16", "17"]},
    ]
    gaps, pref_ratio = calc_gaps_and_preference_ratio(schedule, preferred_ids=["C1", "C2"])
    assert gaps == 2
    assert pref_ratio == pytest.approx(1.0)


def test_cross_day_and_evening_period_gaps_with_partial_preference():
    """跨日含夜間節次測試：週三 38,3b (中間空 39,3a 共 2 節) + 週五連續課無空堂；9 學分中 3 學分為偏好課"""
    schedule = [
        {"course_id": "EV01", "credits": 3, "class_time": ["38", "3b"]},
        {"course_id": "PH101", "credits": 3, "class_time": ["51", "52", "53"]},
        {"course_id": "EE201", "credits": 3, "class_time": ["54", "55", "56"]},
    ]
    gaps, pref_ratio = calc_gaps_and_preference_ratio(schedule, preferred_ids=["EE201"])
    assert gaps == 2
    assert pref_ratio == pytest.approx(1 / 3, rel=1e-3)


def test_empty_schedule_or_empty_preferred_ids_safe():
    """邊界測試：空課表或未提供偏好清單時，不應除以零且應回傳 0 與 0.0"""
    assert calc_gaps_and_preference_ratio([], preferred_ids=["CS101"]) == (0, 0.0)
    schedule = [{"course_id": "CS101", "credits": 3, "class_time": ["12", "13", "14"]}]
    assert calc_gaps_and_preference_ratio(schedule, preferred_ids=[]) == (0, 0.0)
