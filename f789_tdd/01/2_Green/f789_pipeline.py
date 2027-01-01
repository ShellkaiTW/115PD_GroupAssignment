"""
Iteration 5C 全系統端到端推薦管線總控模組（成員 1）
狀態：Green（完成四階段串接、三態轉場摘要、超時保留與參數檢核之最小可行實作）
"""

from pathlib import Path
import sys
import time


def _setup_paths() -> None:
    here = Path(__file__).resolve().parent
    for anc in (here, *here.parents):
        if (anc / "f8").is_dir() or (anc / "data.json").is_file():
            for sub in (
                anc,
                anc / "f8",
                anc / "f9",
                anc / "f7",
                anc / "f789_tdd" / "02" / "3_Refactor",
            ):
                if sub.exists() and str(sub) not in sys.path:
                    sys.path.insert(0, str(sub))
            break


_setup_paths()

try:
    from f8_exhaustive import exhaustive_search
except ImportError:
    exhaustive_search = None

try:
    from f8_backtracking import backtracking_search
except ImportError:
    backtracking_search = None

try:
    from f9_integration import filter_schedules_by_travel_time
except ImportError:
    filter_schedules_by_travel_time = None

try:
    from f9_schedule_checker import check_schedule_travel_time
except ImportError:
    check_schedule_travel_time = None

try:
    from f9_schedule_checker import format_schedule_travel_summary
except ImportError:
    try:
        from f9_integration import format_schedule_travel_summary
    except ImportError:
        format_schedule_travel_summary = None

try:
    from f7_scorer_adapter import rank_schedules_with_preferences
except ImportError:
    try:
        from f7_scorer import score_and_rank_schedules as _score_and_rank

        def rank_schedules_with_preferences(feasible_schedules: list[list[dict]], preferences: dict | None = None) -> list[dict]:
            prefs = preferences or {}
            return _score_and_rank(
                feasible_schedules,
                preferred_ids=prefs.get("preferred_ids"),
                weights=prefs.get("weights"),
                preferred_days=prefs.get("preferred_days"),
            )
    except ImportError:
        rank_schedules_with_preferences = None


def recommend_best_schedules(
    courses_data: list[dict],
    constraints: dict,
    preferences: dict,
    graph: dict,
    room_map: dict,
    algorithm: str = "backtracking",
    check_travel: bool = True,
    top_k: int = 5,
    timeout_seconds: float = 10.0,
) -> dict:
    """串接 F8 搜尋 -> 原始課程還原 -> F9 移動時間過濾 -> F7 偏好評分排序。"""
    if algorithm not in ("backtracking", "exhaustive"):
        raise ValueError(f"不支援的搜尋演算法：{algorithm}")
    if isinstance(top_k, bool) or not isinstance(top_k, int) or top_k < 0:
        raise ValueError("top_k 必須為非負整數")
    if isinstance(timeout_seconds, bool) or not isinstance(timeout_seconds, (int, float)) or timeout_seconds <= 0:
        raise ValueError("timeout_seconds 必須大於 0")
    if not isinstance(courses_data, list) or not isinstance(constraints, dict):
        raise ValueError("courses_data 必須為 list 且 constraints 必須為 dict")

    pipeline_start = time.perf_counter()
    prefs = preferences if preferences is not None else {}
    campus_graph = graph if graph is not None else {}
    building_map = room_map if room_map is not None else {}

    t_f8_start = time.perf_counter()
    f8_courses = []
    course_lookup = {}
    for c in courses_data:
        cid = str(c["course_id"])
        course_lookup[cid] = c
        timeslots = []
        raw_slots = c.get("class_time", c.get("timeslots", []))
        for s in raw_slots:
            if isinstance(s, str) and len(s.strip()) == 2:
                st = s.strip()
                timeslots.append((int(st[0]), st[1].lower()))
            elif isinstance(s, (tuple, list)) and len(s) == 2:
                timeslots.append((int(s[0]), str(s[1]).strip().lower()))

        f8_courses.append({
            "course_id": cid,
            "name": str(c.get("course_name", c.get("name", ""))),
            "credits": int(float(c.get("credits", 0))),
            "is_required": bool(c.get("is_required", False)),
            "capacity": int(c.get("member_limit", c.get("capacity", 0))),
            "enrolled": int(c.get("enrolled", 0)),
            "timeslots": timeslots,
        })

    raw_forb = constraints.get("forbidden_timeslots", constraints.get("unavailable_times", []))
    norm_forbidden = []
    for slot in raw_forb:
        if isinstance(slot, str) and len(slot.strip()) == 2:
            st = slot.strip()
            norm_forbidden.append((int(st[0]), st[1].lower()))
        elif isinstance(slot, (tuple, list)) and len(slot) == 2:
            norm_forbidden.append((int(slot[0]), str(slot[1]).strip().lower()))

    min_c = constraints["min_credits"] if "min_credits" in constraints else constraints["credits_min"]
    max_c = constraints["max_credits"] if "max_credits" in constraints else constraints["credits_max"]
    f8_constraints = {
        "required_course_ids": list(constraints.get("required_course_ids", constraints.get("required_ids", []))),
        "min_credits": min_c,
        "max_credits": max_c,
        "forbidden_timeslots": norm_forbidden,
    }

    search_fn = backtracking_search if algorithm == "backtracking" else exhaustive_search
    if search_fn is None:
        raise ImportError(f"找不到 F8 搜尋函式：{algorithm}")

    f8_res = search_fn(f8_courses, f8_constraints, timeout_seconds=timeout_seconds)
    raw_schedules = []
    for id_list in f8_res["feasible_schedules"]:
        restored = []
        for cid in id_list:
            if cid in course_lookup:
                restored.append(course_lookup[cid])
        raw_schedules.append(restored)
    f8_time = time.perf_counter() - t_f8_start

    t_f9_start = time.perf_counter()
    if check_travel and len(campus_graph) > 0:
        if filter_schedules_by_travel_time is None:
            raise ImportError("找不到 F9 filter_schedules_by_travel_time 函式")
        filtered_schedules = filter_schedules_by_travel_time(raw_schedules, campus_graph, building_map)
    else:
        filtered_schedules = list(raw_schedules)
    f9_time = time.perf_counter() - t_f9_start

    t_f7_start = time.perf_counter()
    if len(filtered_schedules) > 0:
        if rank_schedules_with_preferences is None:
            raise ImportError("找不到 F7 rank_schedules_with_preferences 函式")
        ranked_list = rank_schedules_with_preferences(filtered_schedules, prefs)
    else:
        ranked_list = []
    f7_time = time.perf_counter() - t_f7_start

    recommendations = []
    for idx, item in enumerate(ranked_list[:top_k], start=1):
        sched_courses = item["schedule"] if "schedule" in item else item.get("courses", [])
        if len(campus_graph) > 0:
            if check_schedule_travel_time is None or format_schedule_travel_summary is None:
                raise ImportError("找不到 F9 轉場摘要計算函式")
            travel_detail = check_schedule_travel_time(sched_courses, campus_graph, building_map)
            summary_text = format_schedule_travel_summary(travel_detail)
        else:
            summary_text = "未載入校園地圖，略過轉場時間計算"

        recommendations.append({
            "rank": idx,
            "score": item["score"],
            "metrics": item.get("metrics", {}),
            "courses": sched_courses,
            "travel_summary": summary_text,
        })

    total_elapsed = time.perf_counter() - pipeline_start
    return {
        "algorithm": algorithm,
        "check_travel": bool(check_travel),
        "raw_feasible_count": len(raw_schedules),
        "final_feasible_count": len(filtered_schedules),
        "search_nodes": f8_res["nodes_visited"],
        "elapsed_time": total_elapsed,
        "stage_times": {
            "f8_search": f8_time,
            "f9_filter": f9_time,
            "f7_rank": f7_time,
        },
        "timed_out": bool(f8_res["timed_out"]),
        "recommendations": recommendations,
    }
