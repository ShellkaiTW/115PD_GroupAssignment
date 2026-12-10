"""
F8 驗證模組測試
待測函式：is_valid_complete_schedule / is_valid_partial_schedule
"""
import copy
import sys
from pathlib import Path

CURRENT_DIR = Path(__file__).resolve().parent
if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))

from f8_validator import is_valid_complete_schedule, is_valid_partial_schedule


# =========================================================
# 測試輔助函式
# =========================================================

def make_course(course_id, credits=3, timeslots=None,
                capacity=50, enrolled=10, is_required=False):
    if timeslots is None:
        timeslots = []
    return {
        "course_id": course_id,
        "name": "Course " + course_id,
        "credits": credits,
        "is_required": is_required,
        "capacity": capacity,
        "enrolled": enrolled,
        "timeslots": timeslots,
    }


def make_constraints(required=None, min_c=0, max_c=30, forbidden=None):
    if required is None:
        required = []
    if forbidden is None:
        forbidden = []
    return {
        "required_course_ids": required,
        "min_credits": min_c,
        "max_credits": max_c,
        "forbidden_timeslots": forbidden,
    }


# =========================================================
# is_valid_complete_schedule —— 正常案例
# =========================================================

def test_complete_valid_schedule():
    """合法課表：必修齊全、不衝堂、無禁排、無額滿、學分 9 在 6~12 之間"""
    courses = [
        make_course("CS101", 3, [(1, "1"), (1, "2")], is_required=True),
        make_course("MA101", 3, [(2, "3"), (2, "4")], is_required=True),
        make_course("EE101", 3, [(3, "5")]),
    ]
    cons = make_constraints(required=["CS101", "MA101"], min_c=6, max_c=12)
    assert is_valid_complete_schedule(courses, cons) is True


def test_complete_optional_course_not_required_is_allowed():
    """選了不在必修清單中的課程是允許的"""
    courses = [make_course("CS101", 3, [(1, "1")]),
               make_course("EE101", 3, [(2, "1")])]
    cons = make_constraints(required=["CS101"], min_c=3, max_c=6)
    assert is_valid_complete_schedule(courses, cons) is True


def test_complete_empty_required_list_is_valid():
    """必修清單為空時，不需要檢查必修"""
    courses = [make_course("EE101", 3, [(2, "1")])]
    cons = make_constraints(required=[], min_c=1, max_c=6)
    assert is_valid_complete_schedule(courses, cons) is True


def test_complete_same_day_different_period_no_conflict():
    """同一天、不同節次，不算衝堂"""
    courses = [make_course("A", 3, [(1, "1")]),
               make_course("B", 3, [(1, "2")])]
    cons = make_constraints(min_c=0, max_c=10)
    assert is_valid_complete_schedule(courses, cons) is True


def test_complete_same_period_different_day_no_conflict():
    """不同天、相同節次，不算衝堂（必須比對 (星期, 節次) 整組）"""
    courses = [make_course("A", 3, [(1, "3")]),
               make_course("B", 3, [(2, "3")])]
    cons = make_constraints(min_c=0, max_c=10)
    assert is_valid_complete_schedule(courses, cons) is True


def test_complete_course_with_empty_timeslots_no_conflict():
    """沒有上課時段的課程不會與任何課程衝堂"""
    courses = [make_course("A", 3, []),
               make_course("B", 3, [(1, "1")])]
    cons = make_constraints(min_c=0, max_c=10)
    assert is_valid_complete_schedule(courses, cons) is True


# =========================================================
# is_valid_complete_schedule —— 衝堂
# =========================================================

def test_complete_conflict_single_shared_slot():
    """兩門課共用一個時段 -> False"""
    courses = [make_course("A", 3, [(1, "1"), (1, "2")]),
               make_course("B", 3, [(1, "2"), (1, "3")])]
    cons = make_constraints(min_c=0, max_c=10)
    assert is_valid_complete_schedule(courses, cons) is False


def test_complete_conflict_identical_slots():
    """兩門課時段完全相同 -> False"""
    courses = [make_course("A", 3, [(4, "5")]),
               make_course("B", 3, [(4, "5")])]
    cons = make_constraints(min_c=0, max_c=10)
    assert is_valid_complete_schedule(courses, cons) is False


def test_complete_conflict_between_first_and_third_course():
    """衝堂發生在不相鄰的兩門課（第 1 與第 3 門）-> False"""
    courses = [make_course("A", 2, [(1, "1")]),
               make_course("B", 2, [(2, "1")]),
               make_course("C", 2, [(1, "1")])]
    cons = make_constraints(min_c=0, max_c=10)
    assert is_valid_complete_schedule(courses, cons) is False


def test_complete_conflict_with_letter_periods():
    """節次為 a、b、c 時同樣能偵測衝堂"""
    courses = [make_course("A", 2, [(5, "a")]),
               make_course("B", 2, [(5, "a")])]
    cons = make_constraints(min_c=0, max_c=10)
    assert is_valid_complete_schedule(courses, cons) is False


# =========================================================
# is_valid_complete_schedule —— 禁止安排課程時段
# =========================================================

def test_complete_forbidden_timeslot_hit():
    """課程包含禁排時段 (1, "1") -> False"""
    courses = [make_course("A", 3, [(1, "1"), (1, "2")])]
    cons = make_constraints(min_c=0, max_c=10, forbidden=[(1, "1")])
    assert is_valid_complete_schedule(courses, cons) is False


def test_complete_forbidden_timeslot_not_hit():
    """同一天但不同節次，不算命中禁排 -> True"""
    courses = [make_course("A", 3, [(1, "2")])]
    cons = make_constraints(min_c=0, max_c=10, forbidden=[(1, "1")])
    assert is_valid_complete_schedule(courses, cons) is True


def test_complete_forbidden_timeslot_second_course():
    """禁排時段命中的是第二門課 -> False"""
    courses = [make_course("A", 3, [(1, "2")]),
               make_course("B", 3, [(3, "8")])]
    cons = make_constraints(min_c=0, max_c=10, forbidden=[(3, "8")])
    assert is_valid_complete_schedule(courses, cons) is False


# =========================================================
# is_valid_complete_schedule —— 修課人數已達上限之課程
# =========================================================

def test_complete_full_course_enrolled_equals_capacity():
    """enrolled == capacity 視為額滿 -> False"""
    courses = [make_course("A", 3, [(1, "1")], capacity=40, enrolled=40)]
    cons = make_constraints(min_c=0, max_c=10)
    assert is_valid_complete_schedule(courses, cons) is False


def test_complete_full_course_enrolled_over_capacity():
    """enrolled > capacity 也視為額滿 -> False"""
    courses = [make_course("A", 3, [(1, "1")], capacity=40, enrolled=45)]
    cons = make_constraints(min_c=0, max_c=10)
    assert is_valid_complete_schedule(courses, cons) is False


def test_complete_course_one_seat_left_is_ok():
    """enrolled == capacity - 1（剩一個名額）-> True（邊界）"""
    courses = [make_course("A", 3, [(1, "1")], capacity=40, enrolled=39)]
    cons = make_constraints(min_c=0, max_c=10)
    assert is_valid_complete_schedule(courses, cons) is True


# =========================================================
# is_valid_complete_schedule —— 必修
# =========================================================

def test_complete_missing_required_course():
    """缺少必修 MA101 -> False"""
    courses = [make_course("CS101", 3, [(1, "1")])]
    cons = make_constraints(required=["CS101", "MA101"], min_c=0, max_c=10)
    assert is_valid_complete_schedule(courses, cons) is False


def test_complete_required_nonempty_but_schedule_empty():
    """課表為空但有必修 -> False"""
    cons = make_constraints(required=["CS101"], min_c=0, max_c=10)
    assert is_valid_complete_schedule([], cons) is False


def test_complete_all_required_present_in_any_order():
    """必修齊全，且順序與清單不同 -> True"""
    courses = [make_course("MA101", 3, [(2, "1")]),
               make_course("CS101", 3, [(1, "1")])]
    cons = make_constraints(required=["CS101", "MA101"], min_c=6, max_c=6)
    assert is_valid_complete_schedule(courses, cons) is True


# =========================================================
# is_valid_complete_schedule —— 學分邊界
# =========================================================

def test_complete_credits_below_min():
    """總學分 5 < min 6 -> False"""
    courses = [make_course("A", 2, [(1, "1")]),
               make_course("B", 3, [(2, "1")])]
    cons = make_constraints(min_c=6, max_c=12)
    assert is_valid_complete_schedule(courses, cons) is False


def test_complete_credits_above_max():
    """總學分 13 > max 12 -> False"""
    courses = [make_course("A", 6, [(1, "1")]),
               make_course("B", 7, [(2, "1")])]
    cons = make_constraints(min_c=6, max_c=12)
    assert is_valid_complete_schedule(courses, cons) is False


def test_complete_credits_exactly_min():
    """總學分剛好等於 min -> True"""
    courses = [make_course("A", 3, [(1, "1")]),
               make_course("B", 3, [(2, "1")])]
    cons = make_constraints(min_c=6, max_c=12)
    assert is_valid_complete_schedule(courses, cons) is True


def test_complete_credits_exactly_max():
    """總學分剛好等於 max -> True"""
    courses = [make_course("A", 6, [(1, "1")]),
               make_course("B", 6, [(2, "1")])]
    cons = make_constraints(min_c=6, max_c=12)
    assert is_valid_complete_schedule(courses, cons) is True


def test_complete_credits_min_equals_max():
    """min == max 且總學分剛好相等 -> True"""
    courses = [make_course("A", 4, [(1, "1")])]
    cons = make_constraints(min_c=4, max_c=4)
    assert is_valid_complete_schedule(courses, cons) is True


def test_complete_empty_schedule_with_min_zero():
    """空課表、min=0、無必修 -> True（總學分 0 剛好等於 min）"""
    cons = make_constraints(min_c=0, max_c=10)
    assert is_valid_complete_schedule([], cons) is True


def test_complete_empty_schedule_with_positive_min():
    """空課表但 min > 0 -> False"""
    cons = make_constraints(min_c=1, max_c=10)
    assert is_valid_complete_schedule([], cons) is False


# =========================================================
# is_valid_complete_schedule —— 不合法的學分限制
# =========================================================

def test_complete_min_greater_than_max_returns_false():
    """min > max 為矛盾限制 -> False（即使課表本身合法）"""
    courses = [make_course("A", 3, [(1, "1")])]
    cons = make_constraints(min_c=10, max_c=5)
    assert is_valid_complete_schedule(courses, cons) is False


def test_complete_negative_min_returns_false():
    """min_credits 為負數 -> False"""
    courses = [make_course("A", 3, [(1, "1")])]
    cons = make_constraints(min_c=-1, max_c=10)
    assert is_valid_complete_schedule(courses, cons) is False


def test_complete_negative_max_returns_false():
    """max_credits 為負數 -> False"""
    cons = make_constraints(min_c=0, max_c=-1)
    assert is_valid_complete_schedule([], cons) is False


# =========================================================
# is_valid_complete_schedule —— 多項違規同時存在 / 純函式
# =========================================================

def test_complete_multiple_violations_still_false():
    """同時衝堂 + 額滿 + 缺必修 -> False"""
    courses = [make_course("A", 3, [(1, "1")], capacity=10, enrolled=10),
               make_course("B", 3, [(1, "1")])]
    cons = make_constraints(required=["Z999"], min_c=0, max_c=10)
    assert is_valid_complete_schedule(courses, cons) is False


def test_complete_does_not_mutate_inputs():
    """函式不得修改傳入的 list 與 dict（同時驗證合法輸入回傳 True）"""
    courses = [make_course("A", 3, [(1, "1")]),
               make_course("B", 3, [(2, "1")])]
    cons = make_constraints(required=["A"], min_c=3, max_c=9,
                            forbidden=[(5, "5")])
    courses_before = copy.deepcopy(courses)
    cons_before = copy.deepcopy(cons)
    assert is_valid_complete_schedule(courses, cons) is True
    assert courses == courses_before
    assert cons == cons_before


# =========================================================
# is_valid_partial_schedule —— 正常與邊界測試
# =========================================================

def test_partial_empty_list_with_zero_max_is_true():
    """空清單且 max_credits == 0 -> True（邊界）"""
    assert is_valid_partial_schedule([], make_constraints(max_c=0)) is True


def test_partial_empty_list_with_positive_max_is_true():
    """空清單且 max_credits > 0 -> True"""
    assert is_valid_partial_schedule([], make_constraints(max_c=12)) is True


def test_partial_empty_list_with_negative_max_is_false():
    """空清單但 max_credits < 0 -> False"""
    assert is_valid_partial_schedule([], make_constraints(max_c=-1)) is False


def test_partial_single_valid_course():
    """只選一門合法課程 -> True"""
    courses = [make_course("A", 3, [(1, "1")])]
    assert is_valid_partial_schedule(courses, make_constraints(max_c=12)) is True


def test_partial_below_min_credits_still_true():
    """部分課表未達 min_credits 仍應回傳 True（剪枝不檢查下限）"""
    courses = [make_course("A", 3, [(1, "1")])]
    cons = make_constraints(min_c=20, max_c=24)
    assert is_valid_partial_schedule(courses, cons) is True


def test_partial_missing_required_still_true():
    """部分課表尚未包含必修仍應回傳 True（剪枝不檢查必修）"""
    courses = [make_course("EE101", 3, [(1, "1")])]
    cons = make_constraints(required=["CS101", "MA101"], max_c=12)
    assert is_valid_partial_schedule(courses, cons) is True


def test_partial_same_period_different_day_no_conflict():
    """不同天相同節次 -> True"""
    courses = [make_course("A", 3, [(1, "3")]),
               make_course("B", 3, [(2, "3")])]
    assert is_valid_partial_schedule(courses, make_constraints(max_c=12)) is True


# =========================================================
# is_valid_partial_schedule —— 違規案例
# =========================================================

def test_partial_conflict_returns_false():
    """部分課表出現衝堂 -> False"""
    courses = [make_course("A", 3, [(1, "1"), (1, "2")]),
               make_course("B", 3, [(1, "2")])]
    assert is_valid_partial_schedule(courses, make_constraints(max_c=12)) is False


def test_partial_conflict_between_last_two_courses():
    """衝堂發生在最後兩門課 -> False"""
    courses = [make_course("A", 3, [(1, "1")]),
               make_course("B", 3, [(2, "1")]),
               make_course("C", 3, [(2, "1")])]
    assert is_valid_partial_schedule(courses, make_constraints(max_c=12)) is False


def test_partial_forbidden_timeslot_returns_false():
    """部分課表包含禁排時段 -> False"""
    courses = [make_course("A", 3, [(6, "a")])]
    cons = make_constraints(max_c=12, forbidden=[(6, "a")])
    assert is_valid_partial_schedule(courses, cons) is False


def test_partial_full_course_enrolled_equals_capacity():
    """部分課表包含額滿課程 -> False"""
    courses = [make_course("A", 3, [(1, "1")], capacity=30, enrolled=30)]
    assert is_valid_partial_schedule(courses, make_constraints(max_c=12)) is False


def test_partial_credits_exceed_max_returns_false():
    """目前總學分 13 > max 12 -> False"""
    courses = [make_course("A", 7, [(1, "1")]),
               make_course("B", 6, [(2, "1")])]
    assert is_valid_partial_schedule(courses, make_constraints(max_c=12)) is False


def test_partial_credits_exactly_max_is_true():
    """目前總學分剛好等於 max -> True（邊界）"""
    courses = [make_course("A", 6, [(1, "1")]),
               make_course("B", 6, [(2, "1")])]
    assert is_valid_partial_schedule(courses, make_constraints(max_c=12)) is True


def test_partial_does_not_mutate_inputs():
    """函式不得修改傳入的 list 與 dict（同時驗證合法輸入回傳 True）"""
    courses = [make_course("A", 3, [(1, "1")]),
               make_course("B", 3, [(2, "1")])]
    cons = make_constraints(required=["A"], min_c=3, max_c=9,
                            forbidden=[(5, "5")])
    courses_before = copy.deepcopy(courses)
    cons_before = copy.deepcopy(cons)
    assert is_valid_partial_schedule(courses, cons) is True
    assert courses == courses_before
    assert cons == cons_before

# =========================================================
# 兩個函式的一致性（避免有機會能安排出正確課表的半成品被誤殺）
# =========================================================

def test_complete_valid_implies_partial_valid():
    """合法的完整課表，其任何前綴都必須通過部分課表檢查（剪枝不能誤殺）"""
    courses = [make_course("CS101", 3, [(1, "1")], is_required=True),
               make_course("MA101", 3, [(2, "1")], is_required=True),
               make_course("EE101", 3, [(3, "1")])]
    cons = make_constraints(required=["CS101", "MA101"], min_c=6, max_c=12)
    assert is_valid_complete_schedule(courses, cons) is True
    for i in range(len(courses) + 1):
        prefix = courses[:i]
        assert is_valid_partial_schedule(prefix, cons) is True
