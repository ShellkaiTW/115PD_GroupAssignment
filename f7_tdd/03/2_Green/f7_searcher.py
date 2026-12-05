"""
F7 可行課表搜尋與時段統計模組
狀態：Green
"""

from f7_validator import check_basic_requirements, check_time_conflicts


def search_feasible_schedules(
    required_courses: list,
    elective_courses: list,
    credits_min: float,
    credits_max: float,
    unavailable_times: list,
) -> list:
    """
    單元 3 (Green)：列舉選修課程組合，逐一呼叫驗證函式篩選出可行課表。
    """
    required_ids = [c["course_id"] for c in required_courses]

    # 排除選修池中與必修課重複代號的課程
    clean_electives = []
    seen_ids = set(required_ids)
    for course in elective_courses:
        cid = course.get("course_id")
        if cid not in seen_ids:
            clean_electives.append(course)
            seen_ids.add(cid)

    feasible_results = []

    def _dfs(idx: int, chosen_electives: list):
        if idx == len(clean_electives):
            candidate = list(required_courses) + chosen_electives
            if check_basic_requirements(candidate, required_ids, credits_min, credits_max):
                if check_time_conflicts(candidate, unavailable_times):
                    feasible_results.append(candidate)
            return

        # 分支 1：選取當前選修課
        _dfs(idx + 1, chosen_electives + [clean_electives[idx]])
        # 分支 2：不選當前選修課
        _dfs(idx + 1, chosen_electives)

    _dfs(0, [])
    return feasible_results
