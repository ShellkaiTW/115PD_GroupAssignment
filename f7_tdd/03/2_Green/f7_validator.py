"""
F7 課表必要條件驗證模組
狀態：Refactor
"""


def _is_course_full(course: dict) -> bool:
    """判斷單一課程是否已達人數上限。"""
    if "member_limit" not in course:
        return False
    return int(course.get("enrolled", 0)) >= int(course["member_limit"])


def check_basic_requirements(
    schedule: list,
    required_ids: list,
    credits_min: float,
    credits_max: float,
) -> bool:
    """
    單元 1：檢查課表是否納入所有必修、總學分介於上下限之間、且不包含額滿課程。
    """
    selected_ids = {course.get("course_id") for course in schedule}

    # 避免同一門課重複出現於同一份課表
    if len(selected_ids) != len(schedule):
        return False

    # 必要條件 1：所有指定必修課皆須納入
    if not set(required_ids).issubset(selected_ids):
        return False

    # 必要條件 2：不得包含額滿課程
    if any(_is_course_full(course) for course in schedule):
        return False

    # 必要條件 3：總學分須介於上下限之間
    total_credits = sum(float(course.get("credits", 0)) for course in schedule)
    return float(credits_min) <= total_credits <= float(credits_max)


def _normalize_slots(slots: list) -> list:
    """將時段代碼統一轉為去除空白的小寫字串（如 '5A' -> '5a'）。"""
    return [str(slot).strip().lower() for slot in slots if str(slot).strip()]


def check_time_conflicts(
    schedule: list,
    unavailable_times: list,
) -> bool:
    """
    單元 2 (Refactor)：使用集合 (set) 在單次走訪中完成禁排過濾與衝堂檢查，
    將時間複雜度由 O(N^2 * T^2) 優化為 O(N * T)。
    """
    forbidden_set = set(_normalize_slots(unavailable_times))
    occupied_slots = set()

    for course in schedule:
        for slot in _normalize_slots(course.get("class_time", [])):
            if slot in forbidden_set or slot in occupied_slots:
                return False
            occupied_slots.add(slot)

    return True
