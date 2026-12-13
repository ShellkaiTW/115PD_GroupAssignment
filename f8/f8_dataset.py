"""
F8 測試資料集模組
狀態：Refactor（抽取課程建構與規格查表函式，確保每次呼叫回傳獨立副本且無重複結構）
"""

from typing import Final

SUPPORTED_SIZES: Final[tuple[int, ...]] = (8, 12, 16)


def _make_course(
    course_id: str,
    name: str,
    credits: int,
    timeslots: list[tuple[int, str]],
    *,
    is_required: bool = False,
    capacity: int = 50,
    enrolled: int = 40,
) -> dict:
    """建立符合 F8 共同資料契約的單一課程字典。"""
    return {
        "course_id": course_id,
        "name": name,
        "credits": credits,
        "is_required": is_required,
        "capacity": capacity,
        "enrolled": enrolled,
        "timeslots": list(timeslots),
    }


def _build_course_pool() -> list[dict]:
    """建立固定可重現的 16 門候選課程池（前 8、12、16 門皆具代表性情境）。"""
    return [
        # --- 1~8 門（8 門實驗資料集）---
        _make_course("CS101", "計算機概論", 3, [(1, "2"), (1, "3")], is_required=True, capacity=50, enrolled=42),
        _make_course("CS102", "程式設計一", 3, [(2, "3"), (2, "4")], is_required=True, capacity=50, enrolled=45),
        _make_course("MA101", "微積分甲", 3, [(3, "2"), (3, "3")], capacity=60, enrolled=50),
        _make_course("EE101", "數位邏輯設計", 3, [(3, "3"), (3, "4")], capacity=45, enrolled=38),  # 與 MA101 衝堂
        _make_course("GE101", "英語溝通", 2, [(4, "2"), (4, "3")], capacity=40, enrolled=30),
        _make_course("GE102", "科技與社會", 2, [(4, "5"), (4, "6")], capacity=35, enrolled=35),  # 額滿課程
        _make_course("PE101", "羽球初級", 1, [(1, "1")], capacity=30, enrolled=20),              # 命中禁排時段 (1, "1")
        _make_course("CS103", "離散數學", 3, [(5, "2"), (5, "3")], capacity=50, enrolled=41),
        # --- 9~12 門（擴充為 12 門實驗資料集）---
        _make_course("CS201", "資料結構", 3, [(1, "5"), (1, "6")], capacity=50, enrolled=44),
        _make_course("CS202", "物件導向設計", 3, [(2, "5"), (2, "6")], capacity=45, enrolled=40),
        _make_course("MA201", "線性代數", 3, [(1, "6"), (1, "7")], capacity=55, enrolled=48),   # 與 CS201 衝堂
        _make_course("GE201", "創意思考", 2, [(5, "5"), (5, "6")], capacity=40, enrolled=40),   # 額滿課程
        # --- 13~16 門（擴充為 16 門實驗資料集）---
        _make_course("CS301", "演算法分析", 3, [(3, "6"), (3, "7")], capacity=50, enrolled=39),
        _make_course("CS302", "作業系統", 3, [(4, "6"), (4, "7")], capacity=50, enrolled=43),
        _make_course("CS303", "資料庫系統", 3, [(2, "6"), (2, "7")], capacity=45, enrolled=37),  # 與 CS202 衝堂
        _make_course("GE301", "資料視覺化", 2, [(5, "a"), (5, "b")], capacity=35, enrolled=28),
    ]


def _build_constraints(num_candidates: int) -> dict:
    """依候選課程規模建立對應的限制條件字典。"""
    credit_bounds = {
        8: (9, 14),
        12: (12, 18),
        16: (15, 21),
    }
    min_credits, max_credits = credit_bounds[num_candidates]
    return {
        "required_course_ids": ["CS101", "CS102"],
        "min_credits": min_credits,
        "max_credits": max_credits,
        "forbidden_timeslots": [(1, "1")],
    }


def generate_f8_dataset(num_candidates: int) -> tuple[list[dict], dict]:
    """產生指定規模（8 / 12 / 16 門）的固定候選課程與限制條件。

    Args:
        num_candidates: 候選課程數量，僅支援 8、12、16。

    Returns:
        (candidate_courses, constraints) 的全新副本。

    Raises:
        ValueError: 當 num_candidates 不為整數 8、12 或 16 時拋出。
    """
    if isinstance(num_candidates, bool) or not isinstance(num_candidates, int):
        raise ValueError("num_candidates 必須為整數 8、12 或 16")
    if num_candidates not in SUPPORTED_SIZES:
        raise ValueError(f"僅支援 {SUPPORTED_SIZES} 門候選課程，收到：{num_candidates}")

    candidate_courses = _build_course_pool()[:num_candidates]
    constraints = _build_constraints(num_candidates)
    return candidate_courses, constraints


def get_all_benchmark_datasets() -> dict[int, tuple[list[dict], dict]]:
    """回傳 8、12、16 門三組完整實驗資料集。"""
    return {size: generate_f8_dataset(size) for size in SUPPORTED_SIZES}
