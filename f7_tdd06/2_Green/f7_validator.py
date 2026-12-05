
def _is_course_full(course: dict) -> bool:

    if "member_limit" not in course:
        return False
    return int(course.get("enrolled", 0)) >= int(course["member_limit"])


def check_basic_requirements(
    schedule: list,
    required_ids: list,
    credits_min: float,
    credits_max: float,
) -> bool:
  
    selected_ids = {course.get("course_id") for course in schedule}


    if len(selected_ids) != len(schedule):
        return False


    if not set(required_ids).issubset(selected_ids):
        return False


    if any(_is_course_full(course) for course in schedule):
        return False

   
    total_credits = sum(float(course.get("credits", 0)) for course in schedule)
    return float(credits_min) <= total_credits <= float(credits_max)


def _normalize_slots(slots: list) -> list:

    return [str(slot).strip().lower() for slot in slots if str(slot).strip()]


def check_time_conflicts(
    schedule: list,
    unavailable_times: list,
) -> bool:

    forbidden_set = set(_normalize_slots(unavailable_times))
    occupied_slots = set()

    for course in schedule:
        for slot in _normalize_slots(course.get("class_time", [])):
            if slot in forbidden_set or slot in occupied_slots:
                return False
            occupied_slots.add(slot)

    return True
