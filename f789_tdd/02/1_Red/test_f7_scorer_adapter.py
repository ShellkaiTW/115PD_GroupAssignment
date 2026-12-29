"""
F7 - 偏好評分對接模組單元測試
待測模組：f7_scorer_adapter.py
"""

import copy
import sys
from pathlib import Path

import pytest

CURRENT_DIR = Path(__file__).resolve().parent
PARENT_DIR = CURRENT_DIR.parent
if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))
if str(PARENT_DIR) not in sys.path:
    sys.path.append(str(PARENT_DIR))

from f7_scorer_adapter import rank_schedules_with_preferences


def _sample_schedules() -> tuple[list[dict], list[dict]]:
    """建立兩張對比課表：
    - schedule_compact：集中星期二 2~7 節、無早八、無空堂
    - schedule_preferred：分散星期一、四且含早八與空堂，但都是偏好課程
    """
    schedule_compact = [
        {
            "course_id": "MS101",
            "course_name": "材料導論",
            "credits": 3,
            "class_time": ["22", "23", "24"],
            "class_room": "一教101",
        },
        {
            "course_id": "MS202",
            "course_name": "材料熱力學",
            "credits": 3,
            "class_time": ["25", "26", "27"],
            "class_room": "一教102",
        },
    ]
    schedule_preferred = [
        {
            "course_id": "AI101",
            "course_name": "人工智慧導論",
            "credits": 3,
            "class_time": ["11", "12", "13"],
            "class_room": "六教301",
        },
        {
            "course_id": "DS201",
            "course_name": "資料科學實務",
            "credits": 3,
            "class_time": ["16", "41", "42"],
            "class_room": "共科411",
        },
    ]
    return schedule_compact, schedule_preferred


# =========================================================
# 1. 空課表與預設參數（5 項）
# =========================================================

def test_empty_schedules_returns_empty_list():
    """邊界：傳入空課表清單時回傳 []。"""
    assert rank_schedules_with_preferences([]) == []
    assert rank_schedules_with_preferences([], {"preferred_ids": ["AI101"]}) == []


def test_preferences_none_uses_default_weights():
    """正常：preferences=None 時沿用 F7 預設的權重計算並降冪排序。"""
    compact, preferred = _sample_schedules()
    ranked = rank_schedules_with_preferences([preferred, compact], preferences=None)

    assert len(ranked) == 2
    assert ranked[0]["schedule"] == compact
    assert ranked[0]["score"] == 112.0
    assert ranked[0]["metrics"] == {
        "total_credits": 6.0,
        "school_days": 1,
        "early_classes": 0,
        "total_gaps": 0,
        "pref_ratio": 0.0,
        "conc_ratio": 1.0,
    }
    assert ranked[1]["schedule"] == preferred
    assert ranked[1]["score"] == 69.0
    assert ranked[1]["metrics"]["total_gaps"] == 2
    assert ranked[1]["metrics"]["early_classes"] == 2
    assert ranked[1]["metrics"]["school_days"] == 2


def test_preferences_empty_dict_matches_none():
    """邊界：preferences={} 與 preferences=None 的結果應完全一致。"""
    compact, preferred = _sample_schedules()
    ranked_none = rank_schedules_with_preferences([compact, preferred], None)
    ranked_empty = rank_schedules_with_preferences([compact, preferred], {})
    assert ranked_empty == ranked_none


def test_single_schedule_returns_one_item():
    """邊界：只有一張課表時回傳長度 1 且包含 score、schedule、metrics。"""
    compact, _ = _sample_schedules()
    ranked = rank_schedules_with_preferences([compact])

    assert len(ranked) == 1
    assert set(ranked[0].keys()) == {"schedule", "score", "metrics"}
    assert ranked[0]["score"] == 112.0


def test_does_not_mutate_inputs():
    """純函式：執行後不得修改傳入的課表清單與 preferences 字典。"""
    compact, preferred = _sample_schedules()
    schedules = [preferred, compact]
    prefs = {"preferred_ids": ["AI101"], "weights": {"days": 10.0}, "preferred_days": ["2"]}
    sched_before = copy.deepcopy(schedules)
    prefs_before = copy.deepcopy(prefs)

    rank_schedules_with_preferences(schedules, prefs)

    assert schedules == sched_before
    assert prefs == prefs_before


# =========================================================
# 2. 偏好課程與偏好星期（4 項）
# =========================================================

def test_preferred_ids_increases_pref_ratio_and_score():
    """正常：指定 preferred_ids 會提升偏好學分比例並反映在總分。"""
    compact, preferred = _sample_schedules()
    ranked = rank_schedules_with_preferences(
        [compact, preferred],
        preferences={"preferred_ids": ["AI101"]},
    )

    pref_item = next(item for item in ranked if item["schedule"] == preferred)
    compact_item = next(item for item in ranked if item["schedule"] == compact)
    assert pref_item["metrics"]["pref_ratio"] == 0.5
    assert pref_item["score"] == 84.0
    assert compact_item["metrics"]["pref_ratio"] == 0.0
    assert compact_item["score"] == 112.0


def test_preferred_days_changes_concentration_and_ranking():
    """正常：指定 preferred_days 時，集中度改算「落在偏好星期的節數比例」。"""
    compact, preferred = _sample_schedules()
    ranked = rank_schedules_with_preferences(
        [compact, preferred],
        preferences={
            "preferred_days": ["1", "4"],
            "weights": {"days": 0.0, "gaps": 0.0, "early": 0.0, "pref": 0.0, "conc": 0.5},
        },
    )

    assert ranked[0]["schedule"] == preferred
    assert ranked[0]["metrics"]["conc_ratio"] == 1.0
    assert ranked[0]["score"] == 150.0
    assert ranked[1]["schedule"] == compact
    assert ranked[1]["metrics"]["conc_ratio"] == 0.0
    assert ranked[1]["score"] == 100.0


def test_preferred_ids_unknown_course_gives_zero_ratio():
    """邊界：preferred_ids 內皆為不存在的課號時，pref_ratio 為 0.0。"""
    compact, _ = _sample_schedules()
    ranked = rank_schedules_with_preferences(
        [compact],
        preferences={"preferred_ids": ["NO_SUCH_COURSE"]},
    )
    assert ranked[0]["metrics"]["pref_ratio"] == 0.0
    assert ranked[0]["score"] == 112.0


def test_empty_preferred_days_falls_back_to_compactness():
    """邊界：preferred_days=[] 時沿用原本「無指定偏好日」的算法。"""
    compact, _ = _sample_schedules()
    ranked_empty = rank_schedules_with_preferences([compact], {"preferred_days": []})
    ranked_none = rank_schedules_with_preferences([compact], {"preferred_days": None})
    assert ranked_empty == ranked_none
    assert ranked_empty[0]["metrics"]["conc_ratio"] == 1.0


# =========================================================
# 3. 自訂權重與排序行為（4 項）
# =========================================================

def test_custom_weights_flip_first_place():
    """正常：調高偏好權重、降低早八與空堂扣分後，第一名會換成偏好課表。"""
    compact, preferred = _sample_schedules()
    prefs = {
        "preferred_ids": ["AI101", "DS201"],
        "weights": {"days": 2.0, "gaps": 1.0, "early": 2.0, "pref": 0.9, "conc": 0.1},
    }
    ranked = rank_schedules_with_preferences([compact, preferred], preferences=prefs)

    assert ranked[0]["schedule"] == preferred
    assert ranked[0]["score"] == 187.5
    assert ranked[1]["schedule"] == compact
    assert ranked[1]["score"] == 108.0


def test_partial_custom_weights_keep_other_defaults():
    """邊界：只覆蓋部分權重 key 時，其餘權重沿用 F7 DEFAULT_WEIGHTS。"""
    compact, _ = _sample_schedules()
    # DEFAULT days=8.0 改為 12.0，其餘不變：100 - 12*1 + 0.2*100 = 108.0
    ranked = rank_schedules_with_preferences(
        [compact],
        preferences={"weights": {"days": 12.0, "early": None}},
    )
    assert ranked[0]["score"] == 108.0


def test_tie_breaking_prefers_higher_credits_then_course_id():
    """邊界：同分時依總學分降冪排列；若學分也相同則依課號字典序。"""
    sched_low_credit = [
        {"course_id": "A101", "course_name": "課程A", "credits": 2, "class_time": ["22", "23"]},
    ]
    sched_high_credit = [
        {"course_id": "Z101", "course_name": "課程Z", "credits": 3, "class_time": ["32", "33"]},
    ]
    ranked = rank_schedules_with_preferences([sched_low_credit, sched_high_credit])

    assert ranked[0]["score"] == ranked[1]["score"] == 112.0
    assert ranked[0]["schedule"] == sched_high_credit
    assert ranked[1]["schedule"] == sched_low_credit

    sched_a = [{"course_id": "A101", "course_name": "課程A", "credits": 3, "class_time": ["22", "23"]}]
    sched_b = [{"course_id": "B101", "course_name": "課程B", "credits": 3, "class_time": ["32", "33"]}]
    ranked_same_credit = rank_schedules_with_preferences([sched_b, sched_a])
    assert ranked_same_credit[0]["schedule"] == sched_a
    assert ranked_same_credit[1]["schedule"] == sched_b


def test_extra_preference_keys_are_ignored():
    """邊界：preferences 夾帶其他設定（如 top_k、check_travel）不影響評分。"""
    compact, _ = _sample_schedules()
    ranked = rank_schedules_with_preferences(
        [compact],
        preferences={"top_k": 3, "check_travel": True, "unused": "abc"},
    )
    assert ranked[0]["score"] == 112.0


# =========================================================
# 4. 異常輸入處理（4 項）
# =========================================================

@pytest.mark.parametrize("bad_prefs", ["invalid", ["AI101"], 123, True])
def test_invalid_preferences_type_raises_value_error(bad_prefs):
    """異常：preferences 非 dict 且非 None 時拋出 ValueError，避免忽略錯誤參數。"""
    compact, _ = _sample_schedules()
    with pytest.raises(ValueError):
        rank_schedules_with_preferences([compact], preferences=bad_prefs)
