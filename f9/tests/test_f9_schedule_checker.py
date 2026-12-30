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