"""僅供成員 3 單元測試使用的假驗證器；不要覆蓋正式 f8/f8_validator.py。"""

def is_valid_complete_schedule(selected_courses: list[dict], constraints: dict) -> bool:
    ids = {c["course_id"] for c in selected_courses}
    required = set(constraints["required_course_ids"])
    if not required.issubset(ids):
        return False
    total = sum(c["credits"] for c in selected_courses)
    if not constraints["min_credits"] <= total <= constraints["max_credits"]:
        return False
    occupied = set()
    forbidden = set(constraints["forbidden_timeslots"])
    for course in selected_courses:
        if course["enrolled"] >= course["capacity"]:
            return False
        for slot in course["timeslots"]:
            if slot in occupied or slot in forbidden:
                return False
            occupied.add(slot)
    return True
