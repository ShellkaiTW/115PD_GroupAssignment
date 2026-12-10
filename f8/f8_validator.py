"""
F8 驗證模組
狀態：Refactor（抽出共用檢查，用 set 加速時段比對；行為與 Green 完全相同）
"""


def _has_conflict_or_invalid_course(courses: list, forbidden_timeslots: list) -> bool:
    """
    兩個公開函式共用的檢查。
    只要出現下列任一情況就回傳 True：
      1. 任兩門課時段重疊（衝堂）
      2. 任一時段落在禁排時段
      3. 任一課程額滿（enrolled >= capacity）
    不修改傳入的 list / dict。
    """
    forbidden_set = set(tuple(slot) for slot in forbidden_timeslots)
    used_slots = set()

    for course in courses:
        if course["enrolled"] >= course["capacity"]:
            return True
        for slot in course["timeslots"]:
            slot_key = tuple(slot)
            if slot_key in forbidden_set:
                return True
            if slot_key in used_slots:
                return True
            used_slots.add(slot_key)

    return False


def _total_credits(courses: list) -> int:
    """計算課程清單的總學分。"""
    return sum(course["credits"] for course in courses)


def _has_all_required(courses: list, required_course_ids: list) -> bool:
    """必修課是否全部出現在課程清單中。"""
    selected_ids = {course["course_id"] for course in courses}
    return set(required_course_ids).issubset(selected_ids)


def is_valid_complete_schedule(selected_courses: list, constraints: dict) -> bool:
    """檢查完整課表：不衝堂、不含禁排/額滿、必修齊全、學分介於上下限。"""
    min_credits = constraints["min_credits"]
    max_credits = constraints["max_credits"]

    if min_credits < 0 or max_credits < 0 or min_credits > max_credits:
        return False

    if _has_conflict_or_invalid_course(selected_courses,
                                       constraints["forbidden_timeslots"]):
        return False

    if not _has_all_required(selected_courses, constraints["required_course_ids"]):
        return False

    total = _total_credits(selected_courses)
    return min_credits <= total <= max_credits


def is_valid_partial_schedule(partial_courses: list, constraints: dict) -> bool:
    """回溯剪枝：不衝堂、不含禁排/額滿、目前總學分 <= max_credits（不檢查下限與必修）。"""
    max_credits = constraints["max_credits"]
    if max_credits < 0:
        return False

    if _has_conflict_or_invalid_course(partial_courses,
                                       constraints["forbidden_timeslots"]):
        return False

    return _total_credits(partial_courses) <= max_credits
