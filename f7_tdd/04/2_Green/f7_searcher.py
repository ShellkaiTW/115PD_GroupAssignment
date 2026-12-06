from f7_validator import check_basic_requirements, check_time_conflicts

def _course_slot_set(course: dict) -> set:
    """提取課程標準化後的時段集合。"""
    return {str(t).strip().lower() for t in course.get("class_time", []) if str(t).strip()}

def _is_course_selectable(course: dict, forbidden_slots: set, occupied_slots: set) -> bool:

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
    min_c, max_c = float(credits_min), float(credits_max)
    required_ids = [c["course_id"] for c in required_courses]
    forbidden_slots = {str(t).strip().lower() for t in unavailable_times if str(t).strip()}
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

    seen_ids = set(required_ids)
    valid_electives = []
    for course in elective_courses:
        cid = course.get("course_id")
        if cid not in seen_ids and _is_course_selectable(course, forbidden_slots, base_slots):
            valid_electives.append(course)
            seen_ids.add(cid)

    n = len(valid_electives)
    suffix_credits = [0.0] * (n + 1)
    for i in range(n - 1, -1, -1):
        suffix_credits[i] = suffix_credits[i + 1] + float(valid_electives[i].get("credits", 0))
    feasible_results = []

    def _backtrack(idx: int, chosen: list, curr_credits: float, occupied: set):
        if curr_credits + suffix_credits[idx] < min_c:
            return

        if idx == n:
            if min_c <= curr_credits <= max_c:
                feasible_results.append(list(required_courses) + chosen)
            return

        course = valid_electives[idx]
        c_credits = float(course.get("credits", 0))
        c_slots = _course_slot_set(course)

        if curr_credits + c_credits <= max_c and occupied.isdisjoint(c_slots):
            _backtrack(idx + 1, chosen + [course], curr_credits + c_credits, occupied | c_slots)
        _backtrack(idx + 1, chosen, curr_credits, occupied)
    _backtrack(0, [], base_credits, base_slots)
    return feasible_results

def calc_days_and_early_classes(schedule: list) -> tuple:
    days_list = []
    visited_slots = []
    early_count = 0
    for course in schedule:
        for raw_slot in course.get("class_time", []):
            slot = str(raw_slot).strip().lower()
            if len(slot) >= 2 and slot not in visited_slots:
                visited_slots.append(slot)
                day = slot[0]
                period = slot[1]
                if day not in days_list:
                    days_list.append(day)
                if period == "1":
                    early_count = early_count + 1
    return (len(days_list), early_count)