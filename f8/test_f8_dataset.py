"""
F8 測試資料集模組測試
待測函式：generate_f8_dataset / get_all_benchmark_datasets
相容 pytest 與直接 python3 執行（不依賴第三方套件）
"""

import copy
import sys
from pathlib import Path

CURRENT_DIR = Path(__file__).resolve().parent
if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))

from f8_dataset import generate_f8_dataset, get_all_benchmark_datasets


VALID_DAYS = set(range(1, 8))
VALID_PERIODS = {"1", "2", "3", "4", "5", "6", "7", "8", "9", "a", "b", "c"}
REQUIRED_COURSE_KEYS = {
    "course_id",
    "name",
    "credits",
    "is_required",
    "capacity",
    "enrolled",
    "timeslots",
}
REQUIRED_CONSTRAINT_KEYS = {
    "required_course_ids",
    "min_credits",
    "max_credits",
    "forbidden_timeslots",
}


def _is_feasible(courses: list[dict], constraints: dict) -> bool:
    """獨立輔助檢查：驗證測試資料集至少存在一組可行課表。"""
    min_c = constraints["min_credits"]
    max_c = constraints["max_credits"]
    if min_c < 0 or max_c < 0 or min_c > max_c:
        return False

    forbidden = set(constraints["forbidden_timeslots"])
    used_slots = set()
    total_credits = 0
    selected_ids = set()

    for course in courses:
        if course["enrolled"] >= course["capacity"]:
            return False
        for slot in course["timeslots"]:
            if slot in forbidden or slot in used_slots:
                return False
            used_slots.add(slot)
        total_credits += course["credits"]
        selected_ids.add(course["course_id"])

    if not set(constraints["required_course_ids"]).issubset(selected_ids):
        return False
    return min_c <= total_credits <= max_c


def _has_any_feasible_schedule(courses: list[dict], constraints: dict) -> bool:
    """以簡單回溯確認資料集至少存在一組可行課表。"""
    req_ids = set(constraints["required_course_ids"])
    forbidden = set(constraints["forbidden_timeslots"])
    max_c = constraints["max_credits"]
    chosen: list[dict] = []

    def dfs(idx: int, credits_so_far: int, used: set) -> bool:
        if idx == len(courses):
            return _is_feasible(chosen, constraints)

        course = courses[idx]
        can_take = (
            course["enrolled"] < course["capacity"]
            and credits_so_far + course["credits"] <= max_c
            and all(slot not in forbidden and slot not in used for slot in course["timeslots"])
        )
        if can_take:
            chosen.append(course)
            new_used = used | set(course["timeslots"])
            if dfs(idx + 1, credits_so_far + course["credits"], new_used):
                return True
            chosen.pop()

        if course["course_id"] not in req_ids and not course["is_required"]:
            if dfs(idx + 1, credits_so_far, used):
                return True
        return False

    return dfs(0, 0, set())


def _assert_dataset_schema(size: int) -> None:
    courses, constraints = generate_f8_dataset(size)

    assert isinstance(courses, list)
    assert isinstance(constraints, dict)
    assert len(courses) == size
    assert set(constraints.keys()) == REQUIRED_CONSTRAINT_KEYS

    ids = [c["course_id"] for c in courses]
    assert len(ids) == len(set(ids)), "course_id 不可重複"

    for course in courses:
        assert set(course.keys()) == REQUIRED_COURSE_KEYS
        assert isinstance(course["course_id"], str) and course["course_id"]
        assert isinstance(course["name"], str) and course["name"]
        assert isinstance(course["credits"], int) and course["credits"] > 0
        assert isinstance(course["is_required"], bool)
        assert isinstance(course["capacity"], int) and course["capacity"] >= 1
        assert isinstance(course["enrolled"], int) and course["enrolled"] >= 0
        assert isinstance(course["timeslots"], list) and len(course["timeslots"]) >= 1
        for day, period in course["timeslots"]:
            assert day in VALID_DAYS
            assert period in VALID_PERIODS


def _assert_required_scenarios(size: int) -> None:
    courses, constraints = generate_f8_dataset(size)

    required_from_flag = {c["course_id"] for c in courses if c["is_required"]}
    required_from_cons = set(constraints["required_course_ids"])
    assert len(required_from_flag) >= 2
    assert required_from_flag == required_from_cons

    full_courses = [c for c in courses if c["enrolled"] >= c["capacity"]]
    assert len(full_courses) >= 1

    all_slots = [slot for c in courses for slot in c["timeslots"]]
    assert len(all_slots) > len(set(all_slots)), "須包含部分時段重疊（衝堂）課程"

    assert len(constraints["forbidden_timeslots"]) >= 1
    for day, period in constraints["forbidden_timeslots"]:
        assert day in VALID_DAYS
        assert period in VALID_PERIODS

    assert 0 <= constraints["min_credits"] <= constraints["max_credits"]


# =========================================================
# generate_f8_dataset —— 正常案例（8 / 12 / 16 門課）
# =========================================================

def test_generate_dataset_8_schema():
    """8 門課資料集長度、欄位與型別皆須合法。"""
    _assert_dataset_schema(8)


def test_generate_dataset_12_schema():
    """12 門課資料集長度、欄位與型別皆須合法。"""
    _assert_dataset_schema(12)


def test_generate_dataset_16_schema():
    """16 門課資料集長度、欄位與型別皆須合法。"""
    _assert_dataset_schema(16)


def test_generate_dataset_8_scenarios():
    """8 門課須含 >=2 必修、>=1 額滿、衝堂課程與禁排時段。"""
    _assert_required_scenarios(8)


def test_generate_dataset_12_scenarios():
    """12 門課須含 >=2 必修、>=1 額滿、衝堂課程與禁排時段。"""
    _assert_required_scenarios(12)


def test_generate_dataset_16_scenarios():
    """16 門課須含 >=2 必修、>=1 額滿、衝堂課程與禁排時段。"""
    _assert_required_scenarios(16)


def test_generate_dataset_8_has_feasible_schedule():
    """8 門課資料集必須存在至少 1 組可行課表。"""
    courses, constraints = generate_f8_dataset(8)
    assert _has_any_feasible_schedule(courses, constraints) is True


def test_generate_dataset_12_has_feasible_schedule():
    """12 門課資料集必須存在至少 1 組可行課表。"""
    courses, constraints = generate_f8_dataset(12)
    assert _has_any_feasible_schedule(courses, constraints) is True


def test_generate_dataset_16_has_feasible_schedule():
    """16 門課資料集必須存在至少 1 組可行課表。"""
    courses, constraints = generate_f8_dataset(16)
    assert _has_any_feasible_schedule(courses, constraints) is True


# =========================================================
# generate_f8_dataset —— 可重現性與資料隔離
# =========================================================

def test_generate_dataset_is_deterministic():
    """重複呼叫必須回傳完全一致的資料集（不使用 random）。"""
    for size in (8, 12, 16):
        assert generate_f8_dataset(size) == generate_f8_dataset(size)


def test_generate_dataset_returns_fresh_copy():
    """外部修改回傳結果不得污染後續呼叫。"""
    courses_a, constraints_a = generate_f8_dataset(8)
    snapshot_courses = copy.deepcopy(courses_a)
    snapshot_constraints = copy.deepcopy(constraints_a)

    courses_a[0]["credits"] = 999
    courses_a.pop()
    constraints_a["required_course_ids"].append("FAKE999")

    courses_b, constraints_b = generate_f8_dataset(8)
    assert courses_b == snapshot_courses
    assert constraints_b == snapshot_constraints


# =========================================================
# generate_f8_dataset —— 錯誤與邊界輸入
# =========================================================

def test_generate_dataset_invalid_int_raises_value_error():
    """傳入非 8 / 12 / 16 的整數必須拋出 ValueError。"""
    for invalid_size in (0, -1, 5, 7, 9, 10, 15, 20):
        raised = False
        try:
            generate_f8_dataset(invalid_size)
        except ValueError:
            raised = True
        assert raised, f"預期 {invalid_size!r} 應拋出 ValueError"


def test_generate_dataset_invalid_type_raises_value_error():
    """傳入 bool 或字串等非整數型別必須拋出 ValueError。"""
    for invalid_value in (True, False, "8", None, 8.0):
        raised = False
        try:
            generate_f8_dataset(invalid_value)
        except ValueError:
            raised = True
        assert raised, f"預期 {invalid_value!r} 應拋出 ValueError"


# =========================================================
# get_all_benchmark_datasets —— 批次資料集介面
# =========================================================

def test_get_all_benchmark_datasets_returns_8_12_16():
    """應回傳包含 8、12、16 三組規模的字典，且與單獨呼叫結果一致。"""
    all_datasets = get_all_benchmark_datasets()

    assert isinstance(all_datasets, dict)
    assert set(all_datasets.keys()) == {8, 12, 16}

    for size in (8, 12, 16):
        assert all_datasets[size] == generate_f8_dataset(size)


if __name__ == "__main__":
    test_funcs = [
        (name, fn)
        for name, fn in globals().items()
        if name.startswith("test_") and callable(fn)
    ]
    passed = 0
    failed = 0
    for name, fn in test_funcs:
        try:
            fn()
            print(f"PASSED {name}")
            passed += 1
        except Exception as exc:
            print(f"FAILED {name} -> {type(exc).__name__}: {exc}")
            failed += 1
    print(f"\nSummary: {passed} passed, {failed} failed (total {len(test_funcs)})")
    sys.exit(1 if failed else 0)
