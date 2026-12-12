import time
from itertools import combinations
from f8_validator import is_valid_complete_schedule


def exhaustive_search(
    candidate_courses: list[dict],
    constraints: dict,
    timeout_seconds: float = 10.0,
) -> dict:
    if timeout_seconds <= 0:
        raise ValueError("timeout_seconds 必須大於 0")

    start = time.perf_counter()
    found = []
    nodes = 0
    timed_out = False

    for count in range(len(candidate_courses) + 1):
        for group in combinations(candidate_courses, count):
            if time.perf_counter() - start >= timeout_seconds:
                timed_out = True
                break
            nodes += 1
            if is_valid_complete_schedule(list(group), constraints):
                ids = sorted(course["course_id"] for course in group)
                found.append(ids)
        if timed_out:
            break

    found.sort()
    return {
        "algorithm": "exhaustive",
        "feasible_schedules": found,
        "feasible_count": len(found),
        "nodes_visited": nodes,
        "elapsed_time": time.perf_counter() - start,
        "timed_out": timed_out,
    }
