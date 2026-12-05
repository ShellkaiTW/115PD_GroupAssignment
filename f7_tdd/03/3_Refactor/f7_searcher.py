"""
F7 可行課表搜尋與時段統計模組
狀態：Refactor
"""

from f7_validator import check_basic_requirements, check_time_conflicts


def _course_slot_set(course: dict) -> set:
    """提取課程標準化後的時段集合。"""
    return {str(t).strip().lower() for t in course.get("class_time", []) if str(t).strip()}


def _is_course_selectable(course: dict, forbidden_slots: set, occupied_slots: set) -> bool:
    """判斷單一候選選修課是否未額滿、未踩禁排、且不與既有時段衝堂。"""
    if "member_limit" in course and int(course.get("enrolled", 0)) >= int(course["member_limit"]):
        return False
    slots = _course_slot_set(course)
    if len(slots) != len(course.get("class_time", [])):
        return False
    return slots.isdisjoint(forbidden_slots) and slots.isdisjoint(occupied_slots)


def search_feasible_schedules(
    required_courses: list,
    elective_courses: list,
    credits_min: float,
    credits_max: float,
    unavailable_times: list,
) -> list:
    """
    單元 3 (Refactor)：先驗證必修基底並預篩選修池，再以學分上下界與時段集合進行回溯剪枝。
    """
    min_c, max_c = float(credits_min), float(credits_max)
    required_ids = [c["course_id"] for c in required_courses]
    forbidden_slots = {str(t).strip().lower() for t in unavailable_times if str(t).strip()}

    # 1. 前置檢查：若必修課本身衝堂、踩禁排、額滿或超過學分上限，直接提早結束
    base_credits = sum(float(c.get("credits", 0)) for c in required_courses)
    if base_credits > max_c:
        return []
    if not check_basic_requirements(required_courses, required_ids, 0.0, max_c):
        return []
    if not check_time_conflicts(required_courses, unavailable_times):
        return []

    base_slots = set()
    for req in required_courses:
        base_slots.update(_course_slot_set(req))

    # 2. 預先過濾無效選修課（去重、排除額滿、禁排與必衝突課程）
    seen_ids = set(required_ids)
    valid_electives = []
    for course in elective_courses:
        cid = course.get("course_id")
        if cid not in seen_ids and _is_course_selectable(course, forbidden_slots, base_slots):
            valid_electives.append(course)
            seen_ids.add(cid)

    # 預先計算後綴剩餘可選總學分，供下限剪枝使用
    n = len(valid_electives)
    suffix_credits = [0.0] * (n + 1)
    for i in range(n - 1, -1, -1):
        suffix_credits[i] = suffix_credits[i + 1] + float(valid_electives[i].get("credits", 0))

    feasible_results = []

    def _backtrack(idx: int, chosen: list, curr_credits: float, occupied: set):
        # 剪枝 1：即便把剩餘所有選修都選上，仍達不到最低學分下限
        if curr_credits + suffix_credits[idx] < min_c:
            return

        if idx == n:
            if min_c <= curr_credits <= max_c:
                feasible_results.append(list(required_courses) + chosen)
            return

        course = valid_electives[idx]
        c_credits = float(course.get("credits", 0))
        c_slots = _course_slot_set(course)

        # 剪枝 2：未超學分上限且與目前已選時段無衝突時，才展開「選取」分支
        if curr_credits + c_credits <= max_c and occupied.isdisjoint(c_slots):
            _backtrack(idx + 1, chosen + [course], curr_credits + c_credits, occupied | c_slots)

        # 展開「不選取」分支
        _backtrack(idx + 1, chosen, curr_credits, occupied)

    _backtrack(0, [], base_credits, base_slots)
    return feasible_results
