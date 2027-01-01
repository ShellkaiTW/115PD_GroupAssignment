"""
Iteration 5C 全系統端到端推薦管線總控模組（成員 1：f789_pipeline.py）
狀態：Refactor（抽離資料欄位轉接器、三態轉場摘要建構與各階段計時調度純函式，無全域可變狀態）
"""

from pathlib import Path
import sys
import time

NO_MAP_TRAVEL_NOTICE = "未載入校園地圖，略過轉場時間計算"
SUPPORTED_ALGORITHMS = ("backtracking", "exhaustive")


def _register_module_paths() -> None:
    """自動探索專案根目錄並註冊 f7/、f8/、f9/ 與評分轉接模組路徑。"""
    here = Path(__file__).resolve().parent
    project_root = here
    for ancestor in (here, *here.parents):
        if (ancestor / "f8").is_dir() or (ancestor / "data.json").is_file():
            project_root = ancestor
            break

    candidates = (
        here,
        project_root,
        project_root / "f8",
        project_root / "f9",
        project_root / "f7",
        project_root / "f789_tdd" / "02" / "3_Refactor",
    )
    for folder in candidates:
        if folder.exists():
            folder_str = str(folder)
            if folder_str not in sys.path:
                sys.path.insert(0, folder_str)


_register_module_paths()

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

        def rank_schedules_with_preferences(
            feasible_schedules: list[list[dict]],
            preferences: dict | None = None,
        ) -> list[dict]:
            prefs = preferences or {}
            return _score_and_rank(
                feasible_schedules,
                preferred_ids=prefs.get("preferred_ids"),
                weights=prefs.get("weights"),
                preferred_days=prefs.get("preferred_days"),
            )
    except ImportError:
        rank_schedules_with_preferences = None


def _validate_pipeline_params(
    courses_data: list[dict],
    constraints: dict,
    algorithm: str,
    top_k: int,
    timeout_seconds: float,
) -> None:
    """檢查推薦管線輸入參數型別與邊界合法性。"""
    if not isinstance(algorithm, str) or algorithm not in SUPPORTED_ALGORITHMS:
        raise ValueError(f"algorithm 必須為 {SUPPORTED_ALGORITHMS} 之一，收到：{algorithm!r}")
    if isinstance(top_k, bool) or not isinstance(top_k, int) or top_k < 0:
        raise ValueError(f"top_k 必須為非負整數，收到：{top_k!r}")
    if (
        isinstance(timeout_seconds, bool)
        or not isinstance(timeout_seconds, (int, float))
        or timeout_seconds <= 0
    ):
        raise ValueError(f"timeout_seconds 必須為大於 0 之數值，收到：{timeout_seconds!r}")
    if not isinstance(courses_data, list):
        raise ValueError("courses_data 必須為課程字典串列")
    if not isinstance(constraints, dict):
        raise ValueError("constraints 必須為限制條件字典")


def _parse_single_timeslot(raw_slot) -> tuple[int, str]:
    """將 data.json 時段字串（如 '36'、'5A'）或元組統一轉為 F8 格式 (3, '6')。"""
    if isinstance(raw_slot, str):
        cleaned = raw_slot.strip()
        if len(cleaned) != 2 or not cleaned[0].isdigit():
            raise ValueError(f"不合法的上課時段代碼：{raw_slot!r}")
        return (int(cleaned[0]), cleaned[1].lower())

    if isinstance(raw_slot, (tuple, list)) and len(raw_slot) == 2:
        return (int(raw_slot[0]), str(raw_slot[1]).strip().lower())

    raise ValueError(f"不支援的時段資料格式：{raw_slot!r}")


def _adapt_courses_for_f8(courses_data: list[dict]) -> tuple[list[dict], dict[str, dict]]:
    """將原始 data['courses'] 轉換為 F8 內部課程結構，並同步建立 course_id 反查表。"""
    f8_courses: list[dict] = []
    course_lookup: dict[str, dict] = {}

    for raw_course in courses_data:
        course_id = str(raw_course["course_id"])
        course_lookup[course_id] = raw_course

        source_slots = raw_course.get("class_time", raw_course.get("timeslots", []))
        converted_slots: list[tuple[int, str]] = []
        for slot in source_slots:
            converted_slots.append(_parse_single_timeslot(slot))

        f8_courses.append({
            "course_id": course_id,
            "name": str(raw_course.get("course_name", raw_course.get("name", ""))),
            "credits": int(float(raw_course.get("credits", 0))),
            "is_required": bool(raw_course.get("is_required", False)),
            "capacity": int(raw_course.get("member_limit", raw_course.get("capacity", 0))),
            "enrolled": int(raw_course.get("enrolled", 0)),
            "timeslots": converted_slots,
        })

    return f8_courses, course_lookup


def _adapt_constraints_for_f8(constraints: dict) -> dict:
    """複製並正規化選課限制字典（同時相容 F8 與 F7 欄位鍵名），不修改呼叫端原字典。"""
    raw_forbidden = constraints.get(
        "forbidden_timeslots",
        constraints.get("unavailable_times", []),
    )
    normalized_forbidden: list[tuple[int, str]] = []
    for slot in raw_forbidden:
        normalized_forbidden.append(_parse_single_timeslot(slot))

    min_credits = (
        constraints["min_credits"]
        if "min_credits" in constraints
        else constraints["credits_min"]
    )
    max_credits = (
        constraints["max_credits"]
        if "max_credits" in constraints
        else constraints["credits_max"]
    )
    required_ids = list(
        constraints.get("required_course_ids", constraints.get("required_ids", []))
    )

    return {
        "required_course_ids": required_ids,
        "min_credits": min_credits,
        "max_credits": max_credits,
        "forbidden_timeslots": normalized_forbidden,
    }


def _restore_original_schedules(
    id_schedules: list[list[str]],
    course_lookup: dict[str, dict],
) -> list[list[dict]]:
    """將 F8 輸出之 course_id 清單還原為完整原始課程字典串列，供 F9 與 F7 無縫使用。"""
    restored_schedules: list[list[dict]] = []
    for id_list in id_schedules:
        schedule_dicts: list[dict] = []
        for cid in id_list:
            if cid in course_lookup:
                schedule_dicts.append(course_lookup[cid])
        restored_schedules.append(schedule_dicts)
    return restored_schedules


def _resolve_travel_summary(
    schedule_courses: list[dict],
    campus_graph: dict,
    building_map: dict,
) -> str:
    """依三態規則產出推薦課表轉場摘要：有地圖時皆計算轉場明細，無地圖時回傳降級提示。"""
    if not campus_graph:
        return NO_MAP_TRAVEL_NOTICE

    if check_schedule_travel_time is None or format_schedule_travel_summary is None:
        raise ImportError("尚未載入 F9 課表轉場檢查或摘要格式化函式")

    check_result = check_schedule_travel_time(schedule_courses, campus_graph, building_map)
    return format_schedule_travel_summary(check_result)


def _build_recommendations(
    ranked_items: list[dict],
    top_k: int,
    campus_graph: dict,
    building_map: dict,
) -> list[dict]:
    """截取前 top_k 名課表並組裝標準推薦輸出結構。"""
    recommendations: list[dict] = []
    for rank_idx, item in enumerate(ranked_items[:top_k], start=1):
        courses_list = item["schedule"] if "schedule" in item else item.get("courses", [])
        travel_summary = _resolve_travel_summary(courses_list, campus_graph, building_map)
        recommendations.append({
            "rank": rank_idx,
            "score": item["score"],
            "metrics": item.get("metrics", {}),
            "courses": courses_list,
            "travel_summary": travel_summary,
        })
    return recommendations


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
    """系統 v1.3 端到端最佳課表推薦管線主控函式（F8 硬性搜尋 -> F9 移動過濾 -> F7 偏好排序）。"""
    _validate_pipeline_params(courses_data, constraints, algorithm, top_k, timeout_seconds)

    pipeline_start = time.perf_counter()
    prefs = preferences if preferences is not None else {}
    campus_graph = graph if graph is not None else {}
    building_map = room_map if room_map is not None else {}

    # 階段一：欄位映射、F8 硬性條件搜尋與原始字典還原
    t_f8 = time.perf_counter()
    f8_courses, course_lookup = _adapt_courses_for_f8(courses_data)
    f8_constraints = _adapt_constraints_for_f8(constraints)
    search_fn = backtracking_search if algorithm == "backtracking" else exhaustive_search
    if search_fn is None:
        raise ImportError(f"尚未載入 F8 搜尋演算法模組：{algorithm}")

    f8_result = search_fn(f8_courses, f8_constraints, timeout_seconds=timeout_seconds)
    raw_schedules = _restore_original_schedules(f8_result["feasible_schedules"], course_lookup)
    f8_elapsed = time.perf_counter() - t_f8

    # 階段二：F9 校園移動時間過濾（僅於 check_travel=True 且地圖非空時執行淘汰）
    t_f9 = time.perf_counter()
    if check_travel and campus_graph:
        if filter_schedules_by_travel_time is None:
            raise ImportError("尚未載入 F9 filter_schedules_by_travel_time 函式")
        filtered_schedules = filter_schedules_by_travel_time(raw_schedules, campus_graph, building_map)
    else:
        filtered_schedules = list(raw_schedules)
    f9_elapsed = time.perf_counter() - t_f9

    # 階段三：F7 偏好評分與排名排序
    t_f7 = time.perf_counter()
    if filtered_schedules:
        if rank_schedules_with_preferences is None:
            raise ImportError("尚未載入 F7 rank_schedules_with_preferences 函式")
        ranked_items = rank_schedules_with_preferences(filtered_schedules, prefs)
    else:
        ranked_items = []
    f7_elapsed = time.perf_counter() - t_f7

    # 階段四：截取 top_k 並附加三態轉場步行摘要
    recommendations = _build_recommendations(ranked_items, top_k, campus_graph, building_map)
    total_elapsed = time.perf_counter() - pipeline_start

    return {
        "algorithm": algorithm,
        "check_travel": bool(check_travel),
        "raw_feasible_count": len(raw_schedules),
        "final_feasible_count": len(filtered_schedules),
        "search_nodes": f8_result["nodes_visited"],
        "elapsed_time": total_elapsed,
        "stage_times": {
            "f8_search": f8_elapsed,
            "f9_filter": f9_elapsed,
            "f7_rank": f7_elapsed,
        },
        "timed_out": bool(f8_result["timed_out"]),
        "recommendations": recommendations,
    }
