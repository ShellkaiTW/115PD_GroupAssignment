def _has_conflict_or_invalid_course(courses: list, forbidden_timeslots: list) -> bool:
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
    return sum(course["credits"] for course in courses)


def _has_all_required(courses: list, required_course_ids: list) -> bool:
    selected_ids = {course["course_id"] for course in courses}
    return set(required_course_ids).issubset(selected_ids)


def is_valid_complete_schedule(selected_courses: list, constraints: dict) -> bool:
    min_credits = constraints["min_credits"]
    max_credits = constraints["max_credits"]

    if min_credits < 0 or max_credits < 0 or min_credits > max_credits:
        return False

    if _has_conflict_or_invalid_course(
        selected_courses,
        constraints["forbidden_timeslots"]
    ):
        return False

    if not _has_all_required(
        selected_courses,
        constraints["required_course_ids"]
    ):
        return False

    total = _total_credits(selected_courses)
    return min_credits <= total <= max_credits


def is_valid_partial_schedule(partial_courses: list, constraints: dict) -> bool:
    max_credits = constraints["max_credits"]

    if max_credits < 0:
        return False

    if _has_conflict_or_invalid_course(
        partial_courses,
        constraints["forbidden_timeslots"]
    ):
        return False

    return _total_credits(partial_courses) <= max_credits
