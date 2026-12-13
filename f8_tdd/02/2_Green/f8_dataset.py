"""
F8 測試資料集模組
狀態：Green
"""


def generate_f8_dataset(num_candidates: int) -> tuple[list[dict], dict]:
    """產生指定規模（8 / 12 / 16 門）的固定候選課程與限制條件。"""
    if isinstance(num_candidates, bool) or not isinstance(num_candidates, int):
        raise ValueError("num_candidates 必須為整數 8、12 或 16")
    if num_candidates not in (8, 12, 16):
        raise ValueError("僅支援 8、12 或 16 門候選課程")

    base_courses = [
        {"course_id": "CS101", "name": "計算機概論", "credits": 3, "is_required": True, "capacity": 50, "enrolled": 42, "timeslots": [(1, "2"), (1, "3")]},
        {"course_id": "CS102", "name": "程式設計一", "credits": 3, "is_required": True, "capacity": 50, "enrolled": 45, "timeslots": [(2, "3"), (2, "4")]},
        {"course_id": "MA101", "name": "微積分甲", "credits": 3, "is_required": False, "capacity": 60, "enrolled": 50, "timeslots": [(3, "2"), (3, "3")]},
        {"course_id": "EE101", "name": "數位邏輯設計", "credits": 3, "is_required": False, "capacity": 45, "enrolled": 38, "timeslots": [(3, "3"), (3, "4")]},
        {"course_id": "GE101", "name": "英語溝通", "credits": 2, "is_required": False, "capacity": 40, "enrolled": 30, "timeslots": [(4, "2"), (4, "3")]},
        {"course_id": "GE102", "name": "科技與社會", "credits": 2, "is_required": False, "capacity": 35, "enrolled": 35, "timeslots": [(4, "5"), (4, "6")]},
        {"course_id": "PE101", "name": "羽球初級", "credits": 1, "is_required": False, "capacity": 30, "enrolled": 20, "timeslots": [(1, "1")]},
        {"course_id": "CS103", "name": "離散數學", "credits": 3, "is_required": False, "capacity": 50, "enrolled": 41, "timeslots": [(5, "2"), (5, "3")]},
        {"course_id": "CS201", "name": "資料結構", "credits": 3, "is_required": False, "capacity": 50, "enrolled": 44, "timeslots": [(1, "5"), (1, "6")]},
        {"course_id": "CS202", "name": "物件導向設計", "credits": 3, "is_required": False, "capacity": 45, "enrolled": 40, "timeslots": [(2, "5"), (2, "6")]},
        {"course_id": "MA201", "name": "線性代數", "credits": 3, "is_required": False, "capacity": 55, "enrolled": 48, "timeslots": [(1, "6"), (1, "7")]},
        {"course_id": "GE201", "name": "創意思考", "credits": 2, "is_required": False, "capacity": 40, "enrolled": 40, "timeslots": [(5, "5"), (5, "6")]},
        {"course_id": "CS301", "name": "演算法分析", "credits": 3, "is_required": False, "capacity": 50, "enrolled": 39, "timeslots": [(3, "6"), (3, "7")]},
        {"course_id": "CS302", "name": "作業系統", "credits": 3, "is_required": False, "capacity": 50, "enrolled": 43, "timeslots": [(4, "6"), (4, "7")]},
        {"course_id": "CS303", "name": "資料庫系統", "credits": 3, "is_required": False, "capacity": 45, "enrolled": 37, "timeslots": [(2, "6"), (2, "7")]},
        {"course_id": "GE301", "name": "資料視覺化", "credits": 2, "is_required": False, "capacity": 35, "enrolled": 28, "timeslots": [(5, "a"), (5, "b")]},
    ]

    if num_candidates == 8:
        courses = base_courses[:8]
        constraints = {
            "required_course_ids": ["CS101", "CS102"],
            "min_credits": 9,
            "max_credits": 14,
            "forbidden_timeslots": [(1, "1")],
        }
    elif num_candidates == 12:
        courses = base_courses[:12]
        constraints = {
            "required_course_ids": ["CS101", "CS102"],
            "min_credits": 12,
            "max_credits": 18,
            "forbidden_timeslots": [(1, "1")],
        }
    else:
        courses = base_courses[:16]
        constraints = {
            "required_course_ids": ["CS101", "CS102"],
            "min_credits": 15,
            "max_credits": 21,
            "forbidden_timeslots": [(1, "1")],
        }

    return courses, constraints


def get_all_benchmark_datasets() -> dict[int, tuple[list[dict], dict]]:
    """回傳 8、12、16 門三組完整實驗資料集。"""
    return {
        8: generate_f8_dataset(8),
        12: generate_f8_dataset(12),
        16: generate_f8_dataset(16),
    }
