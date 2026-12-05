import sys
from pathlib import Path

CURRENT_DIR = Path(__file__).resolve().parent
if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))
if (CURRENT_DIR.parent / "f7").exists() and str(CURRENT_DIR.parent / "f7") not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR.parent / "f7"))

from f7_searcher import search_feasible_schedules


# =========================================================
# 單元 3：可行課表搜尋主流程
# 驗證：整合候選課程與必要條件，產出所有可行課表組合
# =========================================================

def _fixed_course_pool():
    required = [
        {
            "course_id": "CS101",
            "course_name": "Python程式設計",
            "credits": 3,
            "member_limit": 50,
            "enrolled": 10,
            "class_time": ["12", "13", "14"],
        }
    ]
    electives = [
        {
            "course_id": "EE101",  # 可行選修 A (3 學分)
            "course_name": "基本電學",
            "credits": 3,
            "member_limit": 50,
            "enrolled": 20,
            "class_time": ["34", "35"],
        },
        {
            "course_id": "MS101",  # 可行選修 B (3 學分)
            "course_name": "材料導論",
            "credits": 3,
            "member_limit": 50,
            "enrolled": 25,
            "class_time": ["22", "23", "24"],
        },
        {
            "course_id": "CONF01",  # 與必修 CS101 於 '14' 衝堂
            "course_name": "衝突選修",
            "credits": 3,
            "member_limit": 50,
            "enrolled": 5,
            "class_time": ["14", "15", "16"],
        },
        {
            "course_id": "FULL01",  # 已額滿選修 (50/50)
            "course_name": "額滿選修",
            "credits": 3,
            "member_limit": 50,
            "enrolled": 50,
            "class_time": ["43", "44", "45"],
        },
        {
            "course_id": "BAN01",  # 踩禁止上課時段 '51'
            "course_name": "禁排時段選修",
            "credits": 3,
            "member_limit": 50,
            "enrolled": 12,
            "class_time": ["51", "52", "53"],
        },
    ]
    return required, electives


def test_search_returns_exact_number_of_feasible_combinations():
    """
    固定測資組合數驗證：
    必修 CS101 (3學分)，有效選修僅 EE101 (3學分) 與 MS101 (3學分)。
    當學分上下限設定為 6 ~ 9 學分、禁止時段 ['51'] 時，可行組合應剛好為 3 組：
    1. [CS101, EE101, MS101] (9學分)
    2. [CS101, EE101] (6學分)
    3. [CS101, MS101] (6學分)
    """
    required, electives = _fixed_course_pool()
    results = search_feasible_schedules(
        required_courses=required,
        elective_courses=electives,
        credits_min=6,
        credits_max=9,
        unavailable_times=["51"],
    )

    assert isinstance(results, list)
    assert len(results) == 3

    combo_id_sets = {frozenset(c["course_id"] for c in sched) for sched in results}
    expected_sets = {
        frozenset({"CS101", "EE101", "MS101"}),
        frozenset({"CS101", "EE101"}),
        frozenset({"CS101", "MS101"}),
    }
    assert combo_id_sets == expected_sets


def test_search_returns_empty_when_required_hits_unavailable_time():
    """若必修課本身踩到禁止上課時段，無法產生任何合法課表 -> 回傳空列表 []"""
    required, electives = _fixed_course_pool()
    results = search_feasible_schedules(
        required_courses=required,
        elective_courses=electives,
        credits_min=3,
        credits_max=9,
        unavailable_times=["12"],  # CS101 包含 '12'
    )
    assert results == []


def test_search_returns_empty_when_cannot_reach_credits_min():
    """若所有合法課程加總仍不到最低學分下限 -> 回傳空列表 []"""
    required, electives = _fixed_course_pool()
    results = search_feasible_schedules(
        required_courses=required,
        elective_courses=electives,
        credits_min=15,  # 最高僅能湊到 9 學分
        credits_max=25,
        unavailable_times=["51"],
    )
    assert results == []


def test_search_does_not_duplicate_required_course_in_electives():
    """若選修候選清單中不小心混入同代號的必修課，不可重複選取同一門課"""
    required, electives = _fixed_course_pool()
    electives_with_dup = required + electives
    results = search_feasible_schedules(
        required_courses=required,
        elective_courses=electives_with_dup,
        credits_min=6,
        credits_max=6,
        unavailable_times=["51"],
    )
    assert len(results) == 2
    for sched in results:
        ids = [c["course_id"] for c in sched]
        assert len(ids) == len(set(ids))
