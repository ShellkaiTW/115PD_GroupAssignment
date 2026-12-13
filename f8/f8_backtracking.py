import time

from f8_validator import (
    is_valid_complete_schedule,
    is_valid_partial_schedule
)


def backtracking_search(
    candidate_courses: list[dict],
    constraints: dict,
    timeout_seconds: float = 10.0
) -> dict:
    """使用深度優先搜尋與剪枝，尋找所有可行課程組合。"""
    if timeout_seconds <= 0:
        raise ValueError("timeout_seconds 必須大於 0")

    start_time = time.perf_counter()

    feasible_schedules = []
    nodes_visited = 0
    timed_out = False

    required_ids = set(constraints["required_course_ids"])
    min_credits = constraints["min_credits"]

    selected = []
    course_count = len(candidate_courses)

    # 預先計算每個位置之後還能取得的總學分，避免重複加總。
    suffix_credits = [0] * (course_count + 1)
    for i in range(course_count - 1, -1, -1):
        suffix_credits[i] = (
            suffix_credits[i + 1]
            + candidate_courses[i]["credits"]
        )

    def dfs(index: int, current_credits: int) -> None:
        nonlocal nodes_visited, timed_out

        if time.perf_counter() - start_time >= timeout_seconds:
            timed_out = True
            return

        nodes_visited += 1

        # 剩餘所有課程都選取仍達不到最低學分，就提前停止。
        if current_credits + suffix_credits[index] < min_credits:
            return

        if index == course_count:
            if is_valid_complete_schedule(selected, constraints):
                schedule = sorted(
                    course["course_id"] for course in selected
                )
                feasible_schedules.append(schedule)
            return

        course = candidate_courses[index]
        course_id = course["course_id"]
        credits = course["credits"]

        # 選擇目前課程。
        selected.append(course)
        if is_valid_partial_schedule(selected, constraints):
            dfs(index + 1, current_credits + credits)
        selected.pop()

        if timed_out:
            return

        # 必修課不能建立「不選這門課」的分支。
        if course_id in required_ids or course["is_required"]:
            return

        # 不選擇目前課程，繼續搜尋下一門。
        dfs(index + 1, current_credits)

    dfs(0, 0)
    feasible_schedules.sort()

    return {
        "algorithm": "backtracking",
        "feasible_schedules": feasible_schedules,
        "feasible_count": len(feasible_schedules),
        "nodes_visited": nodes_visited,
        "elapsed_time": time.perf_counter() - start_time,
        "timed_out": timed_out
    }
