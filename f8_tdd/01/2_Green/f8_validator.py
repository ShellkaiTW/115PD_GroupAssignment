"""
F8 驗證模組
狀態：Green（最低限度讓測試通過；兩個函式各自實作，尚有重複邏輯）
"""


def is_valid_complete_schedule(selected_courses: list, constraints: dict) -> bool:
    """檢查完整課表是否同時滿足所有必要條件。"""
    min_credits = constraints["min_credits"]
    max_credits = constraints["max_credits"]

    # 學分限制本身不合法
    if min_credits < 0 or max_credits < 0 or min_credits > max_credits:
        return False

    # a. 不衝堂
    used_slots = []
    for course in selected_courses:
        for slot in course["timeslots"]:
            if slot in used_slots:
                return False
            used_slots.append(slot)

    # b. 不含禁排時段
    for slot in used_slots:
        if slot in constraints["forbidden_timeslots"]:
            return False

    # c. 不含額滿課程
    for course in selected_courses:
        if course["enrolled"] >= course["capacity"]:
            return False

    # d. 必修齊全
    selected_ids = []
    for course in selected_courses:
        selected_ids.append(course["course_id"])
    for required_id in constraints["required_course_ids"]:
        if required_id not in selected_ids:
            return False

    # e. 總學分介於上下限
    total_credits = 0
    for course in selected_courses:
        total_credits = total_credits + course["credits"]
    if total_credits < min_credits or total_credits > max_credits:
        return False

    return True


def is_valid_partial_schedule(partial_courses: list, constraints: dict) -> bool:
    """回溯搜尋用：檢查部分課表是否可繼續往下搜尋（剪枝）。"""
    max_credits = constraints["max_credits"]
    if max_credits < 0:
        return False

    # a. 不衝堂
    used_slots = []
    for course in partial_courses:
        for slot in course["timeslots"]:
            if slot in used_slots:
                return False
            used_slots.append(slot)

    # b. 不含禁排時段
    for slot in used_slots:
        if slot in constraints["forbidden_timeslots"]:
            return False

    # c. 不含額滿課程
    for course in partial_courses:
        if course["enrolled"] >= course["capacity"]:
            return False

    # d. 目前總學分 <= max_credits
    total_credits = 0
    for course in partial_courses:
        total_credits = total_credits + course["credits"]
    if total_credits > max_credits:
        return False

    return True
