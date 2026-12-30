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

    feasible_schedules = []
    for schedule in candidate_schedules:
        result = check_schedule_travel_time(schedule, graph, room_map)
        if result.get("is_feasible") is True:
            feasible_schedules.append(schedule)
    return feasible_schedules


def query_campus_route(
    graph: dict,
    room_map: dict,
    start_name: str,
    end_name: str,
    mode: str = "dijkstra",
) -> dict:
    if not isinstance(mode, str):
        raise ValueError("mode must be bfs or dijkstra")
    mode_key = mode.strip().lower()
    if mode_key not in ("bfs", "dijkstra"):
        raise ValueError("mode must be bfs or dijkstra")

    safe_rooms = room_map if isinstance(room_map, dict) else {}

    if isinstance(start_name, str) and start_name.strip():
        s_clean = start_name.strip()
        if s_clean in graph:
            start_node = s_clean
        elif get_course_building is not None:
            start_node = get_course_building(s_clean, safe_rooms)
        else:
            start_node = safe_rooms.get(s_clean)
    else:
        start_node = None

    if isinstance(end_name, str) and end_name.strip():
        e_clean = end_name.strip()
        if e_clean in graph:
            end_node = e_clean
        elif get_course_building is not None:
            end_node = get_course_building(e_clean, safe_rooms)
        else:
            end_node = safe_rooms.get(e_clean)
    else:
        end_node = None

    if not start_node or not end_node or start_node not in graph or end_node not in graph:
        return {
            "algorithm": mode_key,
            "reachable": False,
            "path": [],
            "cost": None,
        }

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
        for seg in segments:
            day = seg.get("day")
            day_prefix = f"星期{day} " if day is not None else ""
            from_course = seg.get("from_course") or "未指定課程"
            to_course = seg.get("to_course") or "未指定課程"
            from_building = seg.get("from_building") or "未知建築"
            to_building = seg.get("to_building") or "未知建築"
            avail = seg.get("available_minutes")
            req = seg.get("required_minutes")
            avail_str = f"{avail} 分鐘" if avail is not None else "無法計算"
            req_str = f"{req} 分鐘" if req is not None else "無法計算"
            status_str = "可行" if seg.get("is_valid") else "衝突"
            reason = seg.get("reason", "")
            base_line = (
                f"- [{status_str}] {day_prefix}{from_course}({from_building}) -> "
                f"{to_course}({to_building}) | 可用: {avail_str} | 需求: {req_str}"
            )
            if reason:
                base_line += f" | 原因: {reason}"
            lines.append(base_line)

    if conflicts:
        lines.append(f"異常衝突（共 {len(conflicts)} 筆）：")
        for idx, conf in enumerate(conflicts, start=1):
            day = conf.get("day")
            day_prefix = f"星期{day} " if day is not None else ""
            from_course = conf.get("from_course")
            to_course = conf.get("to_course")
            from_building = conf.get("from_building")
            to_building = conf.get("to_building")
            reason = conf.get("reason", "移動時間不足或地點異常")
            if from_course and to_course:
                fb_text = from_building or "未知建築"
                tb_text = to_building or "未知建築"
                lines.append(f"  {idx}. {day_prefix}{from_course}({fb_text}) -> {to_course}({tb_text})：{reason}")
            else:
                course = from_course or to_course or "未指定課程"
                building = from_building or to_building or "未知建築"
                lines.append(f"  {idx}. {day_prefix}{course}({building})：{reason}")

    return "\n".join(lines)
