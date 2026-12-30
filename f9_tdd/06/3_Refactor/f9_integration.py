try:
    from f9_building_adapter import get_course_building
except ImportError:
    get_course_building = None

try:
    from f9_bfs import bfs_shortest_path
except ImportError:
    bfs_shortest_path = None

try:
    from f9_dijkstra import dijkstra_shortest_path
except ImportError:
    dijkstra_shortest_path = None

try:
    from f9_schedule_checker import check_schedule_travel_time
except ImportError:
    check_schedule_travel_time = None


def _validate_mode(mode: str) -> str:
    if not isinstance(mode, str):
        raise ValueError("mode must be bfs or dijkstra")
    mode_key = mode.strip().lower()
    if mode_key not in ("bfs", "dijkstra"):
        raise ValueError("mode must be bfs or dijkstra")
    return mode_key


def _resolve_building_name(name: str, graph: dict, room_map: dict):
    if not isinstance(name, str):
        return None
    cleaned = name.strip()
    if not cleaned:
        return None
    if cleaned in graph:
        return cleaned
    if get_course_building is not None:
        return get_course_building(cleaned, room_map)
    return room_map.get(cleaned)


def _unreachable_route(algorithm: str) -> dict:
    return {
        "algorithm": algorithm,
        "reachable": False,
        "path": [],
        "cost": None,
    }


def _format_minutes(minutes) -> str:
    return f"{minutes} 分鐘" if minutes is not None else "無法計算"


def _format_single_segment(segment: dict) -> str:
    day = segment.get("day")
    day_prefix = f"星期{day} " if day is not None else ""
    from_course = segment.get("from_course") or "未指定課程"
    to_course = segment.get("to_course") or "未指定課程"
    from_building = segment.get("from_building") or "未知建築"
    to_building = segment.get("to_building") or "未知建築"
    avail_str = _format_minutes(segment.get("available_minutes"))
    req_str = _format_minutes(segment.get("required_minutes"))
    status_str = "可行" if segment.get("is_valid") else "衝突"
    reason = segment.get("reason", "")
    line = (
        f"- [{status_str}] {day_prefix}{from_course}({from_building}) -> "
        f"{to_course}({to_building}) | 可用: {avail_str} | 需求: {req_str}"
    )
    if reason:
        return f"{line} | 原因: {reason}"
    return line


def _format_single_conflict(index: int, conflict: dict) -> str:
    day = conflict.get("day")
    day_prefix = f"星期{day} " if day is not None else ""
    from_course = conflict.get("from_course")
    to_course = conflict.get("to_course")
    from_building = conflict.get("from_building")
    to_building = conflict.get("to_building")
    reason = conflict.get("reason", "移動時間不足或地點異常")
    if from_course and to_course:
        fb_text = from_building or "未知建築"
        tb_text = to_building or "未知建築"
        return f"  {index}. {day_prefix}{from_course}({fb_text}) -> {to_course}({tb_text})：{reason}"
    course = from_course or to_course or "未指定課程"
    building = from_building or to_building or "未知建築"
    return f"  {index}. {day_prefix}{course}({building})：{reason}"


def filter_schedules_by_travel_time(
    candidate_schedules: list[list[dict]],
    graph: dict,
    room_map: dict,
    check_travel: bool = True,
) -> list[list[dict]]:
    if not candidate_schedules:
        return []
    if not check_travel:
        return list(candidate_schedules)
    if check_schedule_travel_time is None:
        raise ImportError("missing f9_schedule_checker module")

    return [
        schedule
        for schedule in candidate_schedules
        if check_schedule_travel_time(schedule, graph, room_map).get("is_feasible") is True
    ]


def query_campus_route(
    graph: dict,
    room_map: dict,
    start_name: str,
    end_name: str,
    mode: str = "dijkstra",
) -> dict:
    mode_key = _validate_mode(mode)
    safe_rooms = room_map if isinstance(room_map, dict) else {}

    start_node = _resolve_building_name(start_name, graph, safe_rooms)
    end_node = _resolve_building_name(end_name, graph, safe_rooms)

    if not start_node or not end_node or start_node not in graph or end_node not in graph:
        return _unreachable_route(mode_key)

    if mode_key == "bfs":
        if bfs_shortest_path is None:
            raise ImportError("missing f9_bfs module")
        return bfs_shortest_path(graph, start_node, end_node)

    if dijkstra_shortest_path is None:
        raise ImportError("missing f9_dijkstra module")
    return dijkstra_shortest_path(graph, start_node, end_node)


def format_schedule_travel_summary(schedule_result: dict) -> str:
    if not schedule_result:
        return "目前無課表移動時間檢查結果。"

    is_feasible = bool(schedule_result.get("is_feasible", False))
    segments = schedule_result.get("segments", [])
    conflicts = schedule_result.get("conflicts", [])

    lines = [
        "課表移動時間檢查結果：可行" if is_feasible else "課表移動時間檢查結果：不可行"
    ]

    if not segments and not conflicts:
        if is_feasible:
            lines.append("所有課程地點皆有效，且無需跨堂移動。")
        else:
            lines.append("課表存在異常，請檢查課程地點與時段資料。")
        return "\n".join(lines)

    if segments:
        lines.append("轉場明細：")
        lines.extend(_format_single_segment(seg) for seg in segments)

    if conflicts:
        lines.append(f"異常衝突（共 {len(conflicts)} 筆）：")
        lines.extend(
            _format_single_conflict(idx, conf) for idx, conf in enumerate(conflicts, start=1)
        )

    return "\n".join(lines)
