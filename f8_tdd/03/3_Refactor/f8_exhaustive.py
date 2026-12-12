"""F8 窮舉搜尋：列舉全部課程子集合，交由 F8 validator 檢查可行性。"""

import time
from itertools import combinations

from f8_validator import is_valid_complete_schedule


def _build_result(schedules: list[list[str]], nodes: int,
                  elapsed: float, timed_out: bool) -> dict:
    schedules.sort()
    return {
        "algorithm": "exhaustive",
        "feasible_schedules": schedules,
        "feasible_count": len(schedules),
        "nodes_visited": nodes,
        "elapsed_time": elapsed,
        "timed_out": timed_out,
    }


def exhaustive_search(
    candidate_courses: list[dict],
    constraints: dict,
    timeout_seconds: float = 10.0,
) -> dict:
    """找出所有可行課表。每驗證一個子集合，就記錄一個搜尋節點。"""
    if timeout_seconds <= 0:
        raise ValueError("timeout_seconds 必須大於 0")

    start = time.perf_counter()
    feasible: list[list[str]] = []
    nodes = 0
    timed_out = False

    # 不一次產生 2^n 個組合，避免佔用不必要的記憶體。
    for size in range(len(candidate_courses) + 1):
        for subset in combinations(candidate_courses, size):
            if time.perf_counter() - start >= timeout_seconds:
                timed_out = True
                break

            nodes += 1
            if is_valid_complete_schedule(list(subset), constraints):
                feasible.append(sorted(course["course_id"] for course in subset))

        if timed_out:
            break

    elapsed = time.perf_counter() - start
    return _build_result(feasible, nodes, elapsed, timed_out)
