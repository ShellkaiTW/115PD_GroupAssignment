REQUIRED_ROUTE_KEYS = {"algorithm", "reachable", "path", "cost"}
REQUIRED_CHECKER_KEYS = {"is_feasible", "segments", "conflicts"}
REQUIRED_PIPELINE_KEYS = {
    "algorithm",
    "check_travel",
    "raw_feasible_count",
    "final_feasible_count",
    "search_nodes",
    "elapsed_time",
    "stage_times",
    "timed_out",
    "recommendations",
}
REQUIRED_STAGE_TIME_KEYS = {"f8_search", "f9_filter", "f7_rank"}
REQUIRED_RECOMMENDATION_KEYS = {"rank", "score", "metrics", "courses", "travel_summary"}
VALID_ALGORITHMS = {"backtracking", "exhaustive"}
EXPECTED_W13_EXPORTS = {
    "f7_scorer": {"score_and_rank_schedules", "DEFAULT_WEIGHTS"},
    "f8_dataset": {"generate_f8_dataset"},
    "f8_exhaustive": {"exhaustive_search"},
    "f8_backtracking": {"backtracking_search"},
    "f9_map_builder": {"load_campus_graph"},
    "f9_building_adapter": {"build_room_to_building_map"},
    "f9_schedule_checker": {"check_schedule_travel_time", "format_schedule_travel_summary"},
    "f9_integration": {"filter_schedules_by_travel_time", "query_campus_route"},
}


def _is_real_int(value) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _parse_timeslots(raw_times: list) -> list[tuple[int, str]]:
    timeslots = []
    for raw_slot in raw_times:
        slot = str(raw_slot).strip().lower()
        if len(slot) >= 2 and slot[0].isdigit():
            timeslots.append((int(slot[0]), slot[1]))
    return timeslots


def _validate_single_course(idx: int, course) -> list[str]:
    if not isinstance(course, dict):
        return [f"courses[{idx}] must be a dict"]
    errors = [
        f"courses[{idx}] missing {key}"
        for key in ("course_id", "course_name", "credits", "class_time")
        if key not in course
    ]
    if "class_time" in course and not isinstance(course["class_time"], list):
        errors.append(f"courses[{idx}].class_time must be a list")
    return errors


def _validate_single_route(idx: int, route, building_set: set[str]) -> list[str]:
    if not isinstance(route, dict):
        return [f"routes[{idx}] must be a dict"]
    errors = []
    src = route.get("from")
    dst = route.get("to")
    minutes = route.get("minutes")
    if src not in building_set:
        errors.append(f"routes[{idx}].from undefined: {src}")
    if dst not in building_set:
        errors.append(f"routes[{idx}].to undefined: {dst}")
    if not _is_real_int(minutes) or minutes <= 0:
        errors.append(f"routes[{idx}].minutes must be positive int")
    return errors


def _validate_single_recommendation(idx: int, rec) -> list[str]:
    if not isinstance(rec, dict):
        return [f"recommendations[{idx}] must be dict"]
    errors = []
    missing = REQUIRED_RECOMMENDATION_KEYS - set(rec.keys())
    if missing:
        errors.append(f"recommendations[{idx}] missing {sorted(missing)}")
    if not isinstance(rec.get("courses"), list):
        errors.append(f"recommendations[{idx}].courses must be list")
    if not isinstance(rec.get("travel_summary"), str):
        errors.append(f"recommendations[{idx}].travel_summary must be str")
    return errors


def build_sample_data_json() -> dict:
    return {
        "courses": [
            {
                "course_id": "CS101",
                "course_name": "程式設計導論",
                "credits": 3,
                "is_required": True,
                "member_limit": 60,
                "enrolled": 45,
                "class_time": ["12", "13", "14"],
                "class_room": "一教101",
            },
            {
                "course_id": "CS102",
                "course_name": "資料結構",
                "credits": 3,
                "is_required": False,
                "member_limit": 50,
                "enrolled": 40,
                "class_time": ["21", "22"],
                "class_room": "三教301",
            },
            {
                "course_id": "MA102",
                "course_name": "微積分二",
                "credits": 3,
                "is_required": False,
                "member_limit": 55,
                "enrolled": 35,
                "class_time": ["23", "24"],
                "class_room": "活動201",
            },
            {
                "course_id": "GE101",
                "course_name": "通識美學",
                "credits": 2,
                "is_required": False,
                "member_limit": 40,
                "enrolled": 20,
                "class_time": ["25", "26"],
                "class_room": "一教202",
            },
        ],
        "classrooms": {
            "第一教學大樓": {"一教101": {}, "一教202": {}},
            "第二教學大樓": {"二教101": {}},
            "第三教學大樓": {"三教301": {}},
            "第四教學大樓": {"四教101": {}},
            "第六教學大樓": {"六教201": {}},
            "分子科學館": {"分科101": {}},
            "綜合科館": {"綜科101": {}},
            "共同科館": {"共科101": {}},
            "圖書館": {"圖資101": {}},
            "學生活動中心": {"活動201": {}},
        },
        "students": [],
        "activities": [],
    }


def build_sample_campus_map() -> dict:
    return {
        "buildings": [
            "第一教學大樓",
            "第二教學大樓",
            "第三教學大樓",
            "第四教學大樓",
            "第六教學大樓",
            "分子科學館",
            "綜合科館",
            "共同科館",
            "圖書館",
            "學生活動中心",
        ],
        "routes": [
            {"from": "第一教學大樓", "to": "第二教學大樓", "minutes": 3},
            {"from": "第二教學大樓", "to": "第三教學大樓", "minutes": 4},
            {"from": "第三教學大樓", "to": "第四教學大樓", "minutes": 3},
            {"from": "第四教學大樓", "to": "第六教學大樓", "minutes": 5},
            {"from": "第一教學大樓", "to": "第六教學大樓", "minutes": 8},
            {"from": "第二教學大樓", "to": "第六教學大樓", "minutes": 4},
            {"from": "第六教學大樓", "to": "分子科學館", "minutes": 5},
            {"from": "分子科學館", "to": "綜合科館", "minutes": 4},
            {"from": "綜合科館", "to": "共同科館", "minutes": 3},
            {"from": "共同科館", "to": "圖書館", "minutes": 4},
            {"from": "圖書館", "to": "第一教學大樓", "minutes": 5},
            {"from": "圖書館", "to": "學生活動中心", "minutes": 6},
            {"from": "學生活動中心", "to": "第六教學大樓", "minutes": 6},
            {"from": "第三教學大樓", "to": "學生活動中心", "minutes": 15},
            {"from": "第一教學大樓", "to": "共同科館", "minutes": 5},
        ],
    }


def build_sample_v13_dataset() -> dict:
    return {
        "data": build_sample_data_json(),
        "campus_map": build_sample_campus_map(),
        "constraints": {
            "required_course_ids": ["CS101"],
            "credits_min": 5,
            "credits_max": 9,
            "unavailable_times": [],
        },
        "preferences": {
            "preferred_ids": ["CS102", "MA102"],
            "weights": {"days": 8.0, "gaps": 5.0, "early": 10.0, "pref": 0.3, "conc": 0.2},
            "preferred_days": ["2"],
        },
    }


def convert_course_to_f8_format(course: dict) -> dict:
    if not isinstance(course, dict):
        raise ValueError("course must be a dict")
    if "course_id" not in course:
        raise ValueError("course missing course_id")

    return {
        "course_id": course["course_id"],
        "name": str(course.get("course_name", "")),
        "credits": int(float(course.get("credits", 0))),
        "is_required": bool(course.get("is_required", False)),
        "capacity": int(course.get("member_limit", 0)),
        "enrolled": int(course.get("enrolled", 0)),
        "timeslots": _parse_timeslots(course.get("class_time", [])),
    }


def restore_schedules_by_id(id_schedules: list[list[str]], courses_data: list[dict]) -> list[list[dict]]:
    if not id_schedules:
        return []
    course_index = {c["course_id"]: c for c in courses_data if isinstance(c, dict) and "course_id" in c}
    return [
        [course_index[cid] for cid in id_list if cid in course_index]
        for id_list in id_schedules
    ]


def validate_data_json_schema(data: dict) -> list[str]:
    if not isinstance(data, dict):
        return ["data must be a dict"]
    errors = []
    courses = data.get("courses")
    if not isinstance(courses, list):
        errors.append("missing or invalid courses list")
    else:
        for idx, course in enumerate(courses):
            errors.extend(_validate_single_course(idx, course))
    classrooms = data.get("classrooms")
    if not isinstance(classrooms, dict):
        errors.append("missing or invalid classrooms dict")
    else:
        for bldg, rooms in classrooms.items():
            if not isinstance(rooms, dict):
                errors.append(f"classrooms[{bldg}] must be a dict")
    return errors


def validate_campus_map_schema(campus_map: dict) -> list[str]:
    if not isinstance(campus_map, dict):
        return ["campus_map must be a dict"]
    errors = []
    buildings = campus_map.get("buildings")
    routes = campus_map.get("routes")
    if not isinstance(buildings, list) or len(buildings) < 10:
        errors.append("buildings must be a list with at least 10 entries")
    building_set = set(buildings) if isinstance(buildings, list) else set()
    if not isinstance(routes, list):
        errors.append("routes must be a list with at least 15 entries")
    else:
        if len(routes) < 15:
            errors.append("routes must be a list with at least 15 entries")
        for idx, route in enumerate(routes):
            errors.extend(_validate_single_route(idx, route, building_set))
    return errors


def validate_route_result_schema(result: dict) -> list[str]:
    if not isinstance(result, dict):
        return ["route result must be a dict"]
    errors = []
    missing = REQUIRED_ROUTE_KEYS - set(result.keys())
    if missing:
        errors.append(f"missing route keys: {sorted(missing)}")
    if result.get("algorithm") not in ("bfs", "dijkstra"):
        errors.append("invalid route algorithm")
    if not isinstance(result.get("reachable"), bool):
        errors.append("reachable must be bool")
    if not isinstance(result.get("path"), list):
        errors.append("path must be list")
    cost = result.get("cost")
    if result.get("reachable") is False:
        if result.get("path") != [] or cost is not None:
            errors.append("unreachable route must have path=[] and cost=None")
    elif result.get("reachable") is True:
        if not _is_real_int(cost) or cost < 0:
            errors.append("reachable route cost must be non-negative int")
    return errors


def validate_checker_result_schema(result: dict) -> list[str]:
    if not isinstance(result, dict):
        return ["checker result must be a dict"]
    errors = []
    missing = REQUIRED_CHECKER_KEYS - set(result.keys())
    if missing:
        errors.append(f"missing checker keys: {sorted(missing)}")
    if not isinstance(result.get("is_feasible"), bool):
        errors.append("is_feasible must be bool")
    if not isinstance(result.get("segments"), list):
        errors.append("segments must be list")
    if not isinstance(result.get("conflicts"), list):
        errors.append("conflicts must be list")
    if result.get("is_feasible") is True and result.get("conflicts"):
        errors.append("feasible checker result must have empty conflicts")
    return errors


def validate_f7_ranked_schema(ranked: list[dict]) -> list[str]:
    if not isinstance(ranked, list):
        return ["ranked result must be list"]
    errors = []
    for idx, item in enumerate(ranked):
        if not isinstance(item, dict):
            errors.append(f"ranked[{idx}] must be dict")
            continue
        errors.extend(
            f"ranked[{idx}] missing {key}"
            for key in ("schedule", "score", "metrics")
            if key not in item
        )
    return errors


def validate_pipeline_result_schema(result: dict) -> list[str]:
    if not isinstance(result, dict):
        return ["pipeline result must be a dict"]
    errors = []
    missing = REQUIRED_PIPELINE_KEYS - set(result.keys())
    if missing:
        errors.append(f"missing pipeline keys: {sorted(missing)}")
    if result.get("algorithm") not in VALID_ALGORITHMS:
        errors.append("invalid pipeline algorithm")
    if not isinstance(result.get("check_travel"), bool):
        errors.append("check_travel must be bool")
    if not isinstance(result.get("timed_out"), bool):
        errors.append("timed_out must be bool")
    stage_times = result.get("stage_times")
    if not isinstance(stage_times, dict):
        errors.append("stage_times must be dict")
    else:
        missing_st = REQUIRED_STAGE_TIME_KEYS - set(stage_times.keys())
        if missing_st:
            errors.append(f"missing stage_times keys: {sorted(missing_st)}")
    recs = result.get("recommendations")
    if not isinstance(recs, list):
        errors.append("recommendations must be list")
    else:
        for idx, rec in enumerate(recs):
            errors.extend(_validate_single_recommendation(idx, rec))
    return errors


def inspect_module_exports(module_exports: dict[str, set[str]]) -> dict[str, list[str]]:
    report = {}
    for mod_name, req_symbols in EXPECTED_W13_EXPORTS.items():
        missing = sorted(req_symbols - module_exports.get(mod_name, set()))
        if missing:
            report[mod_name] = missing
    return report
