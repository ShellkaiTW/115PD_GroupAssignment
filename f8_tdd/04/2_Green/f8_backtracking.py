import time

from f8_validator import (
    is_valid_complete_schedule,
    is_valid_partial_schedule
)


def backtracking_search(candidate_courses, constraints, timeout_seconds=10.0):
    if timeout_seconds <= 0:
        raise ValueError("timeout_seconds 必須大於 0")

    start_time = time.perf_counter()
    feasible_schedules = []
    nodes_visited = 0
    timed_out = False

    required_ids = set(constraints["required_course_ids"])
    min_credits = constraints["min_credits"]
    selected = []

    def dfs(index, current_credits):
        nonlocal nodes_visited, timed_out

        if time.perf_counter() - start_time >= timeout_seconds:
            timed_out = True
            return

        nodes_visited += 1

        remaining_credits = sum(
            course["credits"]
            for course in candidate_courses[index:]
        )
        if current_credits + remaining_credits < min_credits:
            return

        if index == len(candidate_courses):
            if is_valid_complete_schedule(selected, constraints):
                schedule = sorted(
                    course["course_id"] for course in selected
                )
                feasible_schedules.append(schedule)
            return

        course = candidate_courses[index]
        selected.append(course)

        if is_valid_partial_schedule(selected, constraints):
            dfs(index + 1, current_credits + course["credits"])

        selected.pop()

        if timed_out:
            return

        if course["course_id"] in required_ids:
            return

        dfs(index + 1, current_credits)

    dfs(0, 0)
    feasible_schedules.sort()
    elapsed_time = time.perf_counter() - start_time

    return {
        "algorithm": "backtracking",
        "feasible_schedules": feasible_schedules,
        "feasible_count": len(feasible_schedules),
        "nodes_visited": nodes_visited,
        "elapsed_time": elapsed_time,
        "timed_out": timed_out
    }
