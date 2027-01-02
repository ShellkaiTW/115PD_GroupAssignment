from f9_schedule_checker import check_schedule_travel_time


def _sample_graph_and_rooms():
    graph = {
        "第一教學大樓": {"第二教學大樓": 3, "第六教學大樓": 12},
        "第二教學大樓": {"第一教學大樓": 3, "第六教學大樓": 6},
        "第六教學大樓": {"第一教學大樓": 12, "第二教學大樓": 6, "學生活動中心": 6},
        "學生活動中心": {"第六教學大樓": 6},
    }
    room_map = {
        "一教101": "第一教學大樓",
        "二教201": "第二教學大樓",
        "六教301": "第六教學大樓",
        "活動101": "學生活動中心",
    }
    return graph, room_map


def test_is_feasible_when_travel_time_enough():
    """同日兩堂課間隔 10 分鐘，二教 -> 六教步行需 6 分鐘 -> is_feasible=True。"""
    graph, room_map = _sample_graph_and_rooms()
    schedule = [
        {"course_id": "CS101", "class_time": ["21", "22"], "class_room": "二教201"},
        {"course_id": "MA102", "class_time": ["23", "24"], "class_room": "六教301"},
    ]
    result = check_schedule_travel_time(schedule, graph, room_map)
    assert isinstance(result, dict)
    assert result["is_feasible"] is True


def test_is_feasible_false_when_travel_time_insufficient():
    """同日兩堂課間隔 10 分鐘，一教 -> 活動中心最短步行需 15 分鐘 (3+6+6) -> is_feasible=False。"""
    graph, room_map = _sample_graph_and_rooms()
    schedule = [
        {"course_id": "CS101", "class_time": ["21", "22"], "class_room": "一教101"},
        {"course_id": "PE101", "class_time": ["23", "24"], "class_room": "活動101"},
    ]
    result = check_schedule_travel_time(schedule, graph, room_map)
    assert result["is_feasible"] is False


def test_is_feasible_for_same_building():
    """同日兩堂課位於同一棟大樓，所需移動時間為 0 -> is_feasible=True。"""
    graph, room_map = _sample_graph_and_rooms()
    schedule = [
        {"course_id": "CS101", "class_time": ["21"], "class_room": "一教101"},
        {"course_id": "CS102", "class_time": ["22"], "class_room": "一教101"},
    ]
    result = check_schedule_travel_time(schedule, graph, room_map)
    assert result["is_feasible"] is True


def test_is_feasible_for_empty_or_different_days():
    """空課表或跨日單堂課無需跨棟移動 -> is_feasible=True。"""
    graph, room_map = _sample_graph_and_rooms()
    assert check_schedule_travel_time([], graph, room_map)["is_feasible"] is True

    diff_day_schedule = [
        {"course_id": "CS101", "class_time": ["11", "12"], "class_room": "一教101"},
        {"course_id": "PE101", "class_time": ["31", "32"], "class_room": "活動101"},
    ]
    assert check_schedule_travel_time(diff_day_schedule, graph, room_map)["is_feasible"] is True


#step 2


def test_feasible_schedule_records_valid_segment():
    """同日兩堂課間隔 10 分鐘，二教 -> 六教步行 6 分鐘 -> segments 記錄 1 筆且 is_valid=True。"""
    graph, room_map = _sample_graph_and_rooms()
    schedule = [
        {"course_id": "CS101", "class_time": ["21", "22"], "class_room": "二教201"},
        {"course_id": "MA102", "class_time": ["23", "24"], "class_room": "六教301"},
    ]
    result = check_schedule_travel_time(schedule, graph, room_map)
    assert result["is_feasible"] is True
    assert len(result["segments"]) == 1

    seg = result["segments"][0]
    assert seg["day"] == 2
    assert seg["from_course"] == "CS101"
    assert seg["to_course"] == "MA102"
    assert seg["from_building"] == "第二教學大樓"
    assert seg["to_building"] == "第六教學大樓"
    assert seg["available_minutes"] == 10
    assert seg["required_minutes"] == 6
    assert seg["is_valid"] is True
    assert isinstance(seg["reason"], str)


def test_infeasible_schedule_records_invalid_segment():
    """同日兩堂課間隔 10 分鐘，一教 -> 活動中心需 15 分鐘 -> segments 記錄該筆且 is_valid=False。"""
    graph, room_map = _sample_graph_and_rooms()
    schedule = [
        {"course_id": "CS101", "class_time": ["21", "22"], "class_room": "一教101"},
        {"course_id": "PE101", "class_time": ["23", "24"], "class_room": "活動101"},
    ]
    result = check_schedule_travel_time(schedule, graph, room_map)
    assert result["is_feasible"] is False
    assert len(result["segments"]) == 1

    seg = result["segments"][0]
    assert seg["day"] == 2
    assert seg["from_course"] == "CS101"
    assert seg["to_course"] == "PE101"
    assert seg["from_building"] == "第一教學大樓"
    assert seg["to_building"] == "學生活動中心"
    assert seg["available_minutes"] == 10
    assert seg["required_minutes"] == 15
    assert seg["is_valid"] is False
    assert isinstance(seg["reason"], str) and len(seg["reason"]) > 0


def test_same_building_segment_requires_zero_minutes():
    """同日兩堂課位於同一棟大樓 -> required_minutes=0, is_valid=True。"""
    graph, room_map = _sample_graph_and_rooms()
    schedule = [
        {"course_id": "CS101", "class_time": ["21"], "class_room": "一教101"},
        {"course_id": "CS102", "class_time": ["22"], "class_room": "一教101"},
    ]
    result = check_schedule_travel_time(schedule, graph, room_map)
    assert result["is_feasible"] is True
    assert len(result["segments"]) == 1
    assert result["segments"][0]["required_minutes"] == 0
    assert result["segments"][0]["is_valid"] is True


def test_empty_or_different_days_has_empty_segments():
    """空課表或跨日單堂課無需移動 -> is_feasible=True, segments=[]。"""
    graph, room_map = _sample_graph_and_rooms()
    res_empty = check_schedule_travel_time([], graph, room_map)
    assert res_empty["is_feasible"] is True
    assert res_empty["segments"] == []

    diff_day_schedule = [
        {"course_id": "CS101", "class_time": ["11", "12"], "class_room": "一教101"},
        {"course_id": "PE101", "class_time": ["31", "32"], "class_room": "活動101"},
    ]
    res_diff = check_schedule_travel_time(diff_day_schedule, graph, room_map)
    assert res_diff["is_feasible"] is True
    assert res_diff["segments"] == []


def test_multi_segments_chronological_order():
    """同日三堂課（打亂輸入順序）：segments 應依上課時間先後排序輸出兩段明細。"""
    graph, room_map = _sample_graph_and_rooms()
    schedule = [
        {"course_id": "PE101", "class_time": ["24"], "class_room": "活動101"},
        {"course_id": "CS101", "class_time": ["21"], "class_room": "一教101"},
        {"course_id": "MA102", "class_time": ["22", "23"], "class_room": "二教201"},
    ]
    result = check_schedule_travel_time(schedule, graph, room_map)
    assert result["is_feasible"] is False
    assert len(result["segments"]) == 2
    assert [s["from_course"] for s in result["segments"]] == ["CS101", "MA102"]
    assert [s["is_valid"] for s in result["segments"]] == [True, False]