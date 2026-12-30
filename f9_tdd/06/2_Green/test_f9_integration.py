import importlib.util
import sys
from pathlib import Path

CURRENT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = CURRENT_DIR.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
if (CURRENT_DIR.parent / "f9").exists() and str(CURRENT_DIR.parent / "f9") not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR.parent / "f9"))
if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))

_MODULE_NAME = f"f9_integration_{CURRENT_DIR.name}"
_SPEC = importlib.util.spec_from_file_location(_MODULE_NAME, CURRENT_DIR / "f9_integration.py")
f9_integration = importlib.util.module_from_spec(_SPEC)
sys.modules[_MODULE_NAME] = f9_integration
_SPEC.loader.exec_module(f9_integration)

filter_schedules_by_travel_time = f9_integration.filter_schedules_by_travel_time
query_campus_route = f9_integration.query_campus_route
format_schedule_travel_summary = f9_integration.format_schedule_travel_summary

EXPECTED_ROUTE_KEYS = {"algorithm", "reachable", "path", "cost"}


def _sample_graph():
    return {
        "第一教學大樓": {"第二教學大樓": 3, "第六教學大樓": 8},
        "第二教學大樓": {"第一教學大樓": 3, "第六教學大樓": 4},
        "第三教學大樓": {"學生活動中心": 15},
        "第六教學大樓": {"第一教學大樓": 8, "第二教學大樓": 4, "學生活動中心": 6},
        "學生活動中心": {"第三教學大樓": 15, "第六教學大樓": 6},
    }


def _sample_room_map():
    return {
        "一教101": "第一教學大樓",
        "一教202": "第一教學大樓",
        "三教301": "第三教學大樓",
        "六教201": "第六教學大樓",
        "綜合科館": "第六教學大樓",
        "壞教室": "不存在的大樓",
    }


def test_filter_schedules_normal_and_toggle():
    graph = _sample_graph()
    room_map = _sample_room_map()
    sched_ok = [
        {"course_id": "CS101", "class_time": ["11", "12"], "class_room": "一教101"},
        {"course_id": "CS102", "class_time": ["13", "14"], "class_room": "一教202"},
    ]
    sched_bad = [
        {"course_id": "CS201", "class_time": ["21", "22"], "class_room": "三教301"},
        {"course_id": "MA102", "class_time": ["23", "24"], "class_room": "學生活動中心"},
    ]
    candidates = [sched_ok, sched_bad]

    orig_checker = f9_integration.check_schedule_travel_time
    called_count = 0

    def fake_checker(schedule, g, rm):
        nonlocal called_count
        called_count += 1
        ids = [c["course_id"] for c in schedule]
        return {"is_feasible": "CS201" not in ids, "segments": [], "conflicts": []}

    try:
        f9_integration.check_schedule_travel_time = fake_checker
        filtered = filter_schedules_by_travel_time(candidates, graph, room_map, check_travel=True)
        assert filtered == [sched_ok]
        assert called_count == 2
        assert len(candidates) == 2

        called_count = 0
        bypassed = filter_schedules_by_travel_time(candidates, graph, room_map, check_travel=False)
        assert bypassed == [sched_ok, sched_bad]
        assert bypassed is not candidates
        assert called_count == 0
    finally:
        f9_integration.check_schedule_travel_time = orig_checker


def test_filter_schedules_empty_and_missing_module():
    graph = _sample_graph()
    room_map = _sample_room_map()

    assert filter_schedules_by_travel_time([], graph, room_map) == []

    sched_only = [[{"course_id": "CS101", "class_time": ["11"], "class_room": "一教101"}]]
    orig_checker = f9_integration.check_schedule_travel_time
    try:
        f9_integration.check_schedule_travel_time = lambda s, g, rm: {
            "is_feasible": False,
            "segments": [],
            "conflicts": [],
        }
        assert filter_schedules_by_travel_time(sched_only, graph, room_map) == []

        f9_integration.check_schedule_travel_time = None
        raised = False
        try:
            filter_schedules_by_travel_time(sched_only, graph, room_map, check_travel=True)
        except ImportError:
            raised = True
        assert raised is True
    finally:
        f9_integration.check_schedule_travel_time = orig_checker


def test_query_campus_route_dijkstra_and_bfs():
    graph = _sample_graph()
    room_map = _sample_room_map()

    orig_bfs = f9_integration.bfs_shortest_path
    orig_dijk = f9_integration.dijkstra_shortest_path
    seen_calls = []

    def fake_bfs(g, start, end):
        seen_calls.append(("bfs", start, end))
        return {
            "algorithm": "bfs",
            "reachable": True,
            "path": [start, end],
            "cost": 1,
        }

    def fake_dijkstra(g, start, end):
        seen_calls.append(("dijkstra", start, end))
        return {
            "algorithm": "dijkstra",
            "reachable": True,
            "path": [start, "第二教學大樓", end],
            "cost": 7,
        }

    try:
        f9_integration.bfs_shortest_path = fake_bfs
        f9_integration.dijkstra_shortest_path = fake_dijkstra

        d_res = query_campus_route(graph, room_map, "一教101", "六教201", mode="dijkstra")
        assert set(d_res.keys()) == EXPECTED_ROUTE_KEYS
        assert d_res["algorithm"] == "dijkstra"
        assert d_res["reachable"] is True
        assert d_res["cost"] == 7

        b_res = query_campus_route(graph, room_map, "一教101", "六教201", mode="BFS")
        assert set(b_res.keys()) == EXPECTED_ROUTE_KEYS
        assert b_res["algorithm"] == "bfs"
        assert b_res["cost"] == 1

        assert seen_calls == [
            ("dijkstra", "第一教學大樓", "第六教學大樓"),
            ("bfs", "第一教學大樓", "第六教學大樓"),
        ]
    finally:
        f9_integration.bfs_shortest_path = orig_bfs
        f9_integration.dijkstra_shortest_path = orig_dijk


def test_query_campus_route_priority_and_boundaries():
    graph = _sample_graph()
    graph["綜合科館"] = {"第六教學大樓": 5}
    room_map = _sample_room_map()

    orig_dijk = f9_integration.dijkstra_shortest_path
    orig_adapter = f9_integration.get_course_building
    seen_pairs = []

    def fake_dijkstra(g, start, end):
        seen_pairs.append((start, end))
        return {
            "algorithm": "dijkstra",
            "reachable": True,
            "path": [start] if start == end else [start, end],
            "cost": 0 if start == end else 5,
        }

    try:
        f9_integration.dijkstra_shortest_path = fake_dijkstra
        f9_integration.get_course_building = None

        same_name_res = query_campus_route(graph, room_map, "綜合科館", "六教201", mode="dijkstra")
        assert same_name_res["reachable"] is True
        assert seen_pairs[-1] == ("綜合科館", "第六教學大樓")

        same_building_res = query_campus_route(graph, room_map, "一教101", "一教202", mode="dijkstra")
        assert same_building_res["reachable"] is True
        assert same_building_res["cost"] == 0
        assert seen_pairs[-1] == ("第一教學大樓", "第一教學大樓")

        unknown_room = query_campus_route(graph, room_map, "不存在教室", "六教201", mode="dijkstra")
        assert unknown_room == {"algorithm": "dijkstra", "reachable": False, "path": [], "cost": None}

        missing_bldg = query_campus_route(graph, room_map, "壞教室", "六教201", mode="bfs")
        assert missing_bldg == {"algorithm": "bfs", "reachable": False, "path": [], "cost": None}

        empty_name = query_campus_route(graph, room_map, "   ", "六教201", mode="dijkstra")
        assert empty_name == {"algorithm": "dijkstra", "reachable": False, "path": [], "cost": None}
    finally:
        f9_integration.dijkstra_shortest_path = orig_dijk
        f9_integration.get_course_building = orig_adapter


def test_query_campus_route_invalid_mode():
    graph = _sample_graph()
    room_map = _sample_room_map()
    for bad_mode in ["dfs", "astar", "", 123]:
        raised = False
        try:
            query_campus_route(graph, room_map, "第一教學大樓", "第六教學大樓", mode=bad_mode)
        except ValueError:
            raised = True
        assert raised is True


def test_format_schedule_travel_summary_and_integration():
    empty_text = format_schedule_travel_summary({})
    assert isinstance(empty_text, str) and len(empty_text.strip()) > 0

    feasible_empty_text = format_schedule_travel_summary({
        "is_feasible": True,
        "segments": [],
        "conflicts": [],
    })
    assert "可行" in feasible_empty_text
    assert "無需跨堂移動" in feasible_empty_text

    feasible_text = format_schedule_travel_summary({
        "is_feasible": True,
        "segments": [
            {
                "day": 1,
                "from_course": "CS101",
                "to_course": "CS102",
                "from_building": "第一教學大樓",
                "to_building": "第二教學大樓",
                "available_minutes": 10,
                "required_minutes": 3,
                "is_valid": True,
                "reason": "",
            }
        ],
        "conflicts": [],
    })
    assert "可行" in feasible_text
    assert "CS101" in feasible_text
    assert "第一教學大樓" in feasible_text
    assert "10 分鐘" in feasible_text
    assert "3 分鐘" in feasible_text

    conflict_text = format_schedule_travel_summary({
        "is_feasible": False,
        "segments": [
            {
                "day": 2,
                "from_course": "CS201",
                "to_course": "MA102",
                "from_building": "第三教學大樓",
                "to_building": "學生活動中心",
                "available_minutes": 10,
                "required_minutes": 15,
                "is_valid": False,
                "reason": "移動時間不足（可用 10 分鐘 < 需求 15 分鐘）",
            }
        ],
        "conflicts": [
            {
                "day": 2,
                "from_course": "CS201",
                "to_course": "MA102",
                "from_building": "第三教學大樓",
                "to_building": "學生活動中心",
                "available_minutes": 10,
                "required_minutes": 15,
                "reason": "移動時間不足（可用 10 分鐘 < 需求 15 分鐘）",
            }
        ],
    })
    assert "不可行" in conflict_text
    assert "衝突" in conflict_text
    assert "移動時間不足（可用 10 分鐘 < 需求 15 分鐘）" in conflict_text
    assert "共 1 筆" in conflict_text

    missing_loc_text = format_schedule_travel_summary({
        "is_feasible": False,
        "segments": [],
        "conflicts": [
            {
                "day": 3,
                "from_course": "XX999",
                "to_course": None,
                "from_building": None,
                "to_building": None,
                "available_minutes": None,
                "required_minutes": None,
                "reason": "查無建築物",
            }
        ],
    })
    assert "不可行" in missing_loc_text
    assert "XX999" in missing_loc_text
    assert "未知建築" in missing_loc_text
    assert "查無建築物" in missing_loc_text

    if (
        f9_integration.check_schedule_travel_time is not None
        and f9_integration.bfs_shortest_path is not None
        and f9_integration.dijkstra_shortest_path is not None
        and f9_integration.get_course_building is not None
    ):
        real_graph = _sample_graph()
        real_rooms = _sample_room_map()
        real_d = query_campus_route(real_graph, real_rooms, "一教101", "六教201", mode="dijkstra")
        real_b = query_campus_route(real_graph, real_rooms, "一教101", "六教201", mode="bfs")
        assert real_d["reachable"] is True and set(real_d.keys()) == EXPECTED_ROUTE_KEYS
        assert real_b["reachable"] is True and set(real_b.keys()) == EXPECTED_ROUTE_KEYS
        sched_list = [
            [{"course_id": "CS101", "class_time": ["11"], "class_room": "一教101"}],
        ]
        res_list = filter_schedules_by_travel_time(sched_list, real_graph, real_rooms)
        assert isinstance(res_list, list)
