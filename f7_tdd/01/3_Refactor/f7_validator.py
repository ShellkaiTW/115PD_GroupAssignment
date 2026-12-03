"""
F7 驗證模組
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
