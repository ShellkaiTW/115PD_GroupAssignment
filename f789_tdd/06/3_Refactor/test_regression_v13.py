import ast
import importlib.util
import json
import sys
from pathlib import Path

CURRENT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = CURRENT_DIR.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))

_MODULE_NAME = f"regression_fixtures_{CURRENT_DIR.name}"
_SPEC = importlib.util.spec_from_file_location(_MODULE_NAME, CURRENT_DIR / "regression_fixtures.py")
fixtures = importlib.util.module_from_spec(_SPEC)
sys.modules[_MODULE_NAME] = fixtures
_SPEC.loader.exec_module(fixtures)

build_sample_data_json = fixtures.build_sample_data_json
build_sample_campus_map = fixtures.build_sample_campus_map
build_sample_v13_dataset = fixtures.build_sample_v13_dataset
convert_course_to_f8_format = fixtures.convert_course_to_f8_format
restore_schedules_by_id = fixtures.restore_schedules_by_id
validate_data_json_schema = fixtures.validate_data_json_schema
validate_campus_map_schema = fixtures.validate_campus_map_schema
validate_route_result_schema = fixtures.validate_route_result_schema
validate_checker_result_schema = fixtures.validate_checker_result_schema
validate_f7_ranked_schema = fixtures.validate_f7_ranked_schema
validate_pipeline_result_schema = fixtures.validate_pipeline_result_schema
inspect_module_exports = fixtures.inspect_module_exports

LEGACY_MODULE_DIRS = [
    "F1_search",
    "f1_add",
    "f1_delete",
    "f1_edit",
    "f2_courses_selection",
    "f3_timetable",
    "f4_AactivitySystem",
    "f4_cancel",
    "f4_edit",
    "f5",
    "f7",
    "f8",
    "f9",
]


def test_convert_course_to_f8_format_and_non_mutation():
    raw_course = {
        "course_id": "CS201",
        "course_name": "演算法",
        "credits": "3.0",
        "member_limit": 55,
        "class_time": ["36", "5A"],
        "class_room": "三教301",
    }
    snapshot = dict(raw_course)
    converted = convert_course_to_f8_format(raw_course)

    assert converted == {
        "course_id": "CS201",
        "name": "演算法",
        "credits": 3,
        "is_required": False,
        "capacity": 55,
        "enrolled": 0,
        "timeslots": [(3, "6"), (5, "a")],
    }
    assert raw_course == snapshot
    assert "class_room" in raw_course


def test_convert_course_invalid_slots_and_non_dict():
    minimal = {"course_id": "X001", "class_time": ["", "x", "23"]}
    converted = convert_course_to_f8_format(minimal)
    assert converted["timeslots"] == [(2, "3")]
    assert converted["name"] == ""
    assert converted["credits"] == 0

    for bad_input in [None, "CS101", {}]:
        raised = False
        try:
            convert_course_to_f8_format(bad_input)
        except ValueError:
            raised = True
        assert raised is True


def test_restore_schedules_by_id_roundtrip():
    data = build_sample_data_json()
    courses = data["courses"]
    restored = restore_schedules_by_id([["CS101", "CS102"], ["CS101", "UNKNOWN"]], courses)

    assert len(restored) == 2
    assert [c["course_id"] for c in restored[0]] == ["CS101", "CS102"]
    assert restored[0][0]["class_room"] == "一教101"
    assert restored[0][0]["class_time"] == ["12", "13", "14"]
    assert [c["course_id"] for c in restored[1]] == ["CS101"]
    assert restore_schedules_by_id([], courses) == []


def test_validate_data_json_and_campus_map_schema():
    sample_data = build_sample_data_json()
    sample_map = build_sample_campus_map()

    assert validate_data_json_schema(sample_data) == []
    assert validate_campus_map_schema(sample_map) == []

    bad_data = {"courses": [{"course_id": "A1"}], "classrooms": {"大樓": []}}
    data_errors = validate_data_json_schema(bad_data)
    assert len(data_errors) >= 2

    bad_map = {
        "buildings": ["A", "B"],
        "routes": [{"from": "A", "to": "Z", "minutes": -3}],
    }
    map_errors = validate_campus_map_schema(bad_map)
    assert len(map_errors) >= 3

    real_data_path = PROJECT_ROOT / "data.json"
    if real_data_path.exists():
        real_data = json.loads(real_data_path.read_text(encoding="utf-8"))
        assert validate_data_json_schema(real_data) == []

    real_map_path = PROJECT_ROOT / "campus_map.json"
    if real_map_path.exists():
        real_map = json.loads(real_map_path.read_text(encoding="utf-8"))
        assert validate_campus_map_schema(real_map) == []


def test_validate_f9_route_and_checker_schemas():
    ok_route = {
        "algorithm": "dijkstra",
        "reachable": True,
        "path": ["第一教學大樓", "第二教學大樓"],
        "cost": 3,
    }
    unreach_route = {
        "algorithm": "bfs",
        "reachable": False,
        "path": [],
        "cost": None,
    }
    bad_route = {
        "algorithm": "dfs",
        "reachable": False,
        "path": ["第一教學大樓"],
        "cost": 5,
    }
    assert validate_route_result_schema(ok_route) == []
    assert validate_route_result_schema(unreach_route) == []
    assert len(validate_route_result_schema(bad_route)) >= 2

    ok_checker = {"is_feasible": True, "segments": [], "conflicts": []}
    bad_checker = {"is_feasible": True, "segments": [], "conflicts": [{"reason": "x"}]}
    assert validate_checker_result_schema(ok_checker) == []
    assert len(validate_checker_result_schema(bad_checker)) == 1


def test_validate_f7_and_pipeline_result_schemas():
    data = build_sample_data_json()
    ranked = [
        {"schedule": [data["courses"][0]], "score": 88.5, "metrics": {"school_days": 1}}
    ]
    assert validate_f7_ranked_schema(ranked) == []
    assert len(validate_f7_ranked_schema([{"score": 10.0}])) == 2

    pipeline_ok = {
        "algorithm": "backtracking",
        "check_travel": True,
        "raw_feasible_count": 3,
        "final_feasible_count": 2,
        "search_nodes": 12,
        "elapsed_time": 0.004,
        "stage_times": {"f8_search": 0.002, "f9_filter": 0.001, "f7_rank": 0.001},
        "timed_out": False,
        "recommendations": [
            {
                "rank": 1,
                "score": 88.5,
                "metrics": {"school_days": 1},
                "courses": [data["courses"][0]],
                "travel_summary": "課表移動時間檢查結果：可行",
            }
        ],
    }
    assert validate_pipeline_result_schema(pipeline_ok) == []

    pipeline_empty = dict(pipeline_ok)
    pipeline_empty["final_feasible_count"] = 0
    pipeline_empty["recommendations"] = []
    assert validate_pipeline_result_schema(pipeline_empty) == []

    pipeline_bad = {"algorithm": "greedy", "check_travel": "yes", "stage_times": {}, "recommendations": [{}]}
    assert len(validate_pipeline_result_schema(pipeline_bad)) >= 4


def test_contract_alignment_inspector_detects_mismatches():
    aligned = {
        "f7_scorer": {"score_and_rank_schedules", "DEFAULT_WEIGHTS"},
        "f8_dataset": {"generate_f8_dataset"},
        "f8_exhaustive": {"exhaustive_search"},
        "f8_backtracking": {"backtracking_search"},
        "f9_map_builder": {"load_campus_graph"},
        "f9_building_adapter": {"build_room_to_building_map"},
        "f9_schedule_checker": {"check_schedule_travel_time", "format_schedule_travel_summary"},
        "f9_integration": {"filter_schedules_by_travel_time", "query_campus_route"},
    }
    assert inspect_module_exports(aligned) == {}

    actual_w12_like = dict(aligned)
    actual_w12_like["f7_scorer"] = {"score_and_rank_schedules"}
    actual_w12_like["f9_map_builder"] = {"build_campus_graph"}
    actual_w12_like["f9_schedule_checker"] = {"check_schedule_travel_time"}
    actual_w12_like["f9_integration"] = {
        "filter_schedules_by_travel_time",
        "query_campus_route",
        "format_schedule_travel_summary",
    }
    diff = inspect_module_exports(actual_w12_like)
    assert diff["f7_scorer"] == ["DEFAULT_WEIGHTS"]
    assert diff["f9_map_builder"] == ["load_campus_graph"]
    assert diff["f9_schedule_checker"] == ["format_schedule_travel_summary"]


def test_v13_repo_syntax_and_existing_modules_regression():
    bundle = build_sample_v13_dataset()
    assert isinstance(bundle, dict)
    assert validate_data_json_schema(bundle["data"]) == []
    assert validate_campus_map_schema(bundle["campus_map"]) == []
    f8_courses = [convert_course_to_f8_format(c) for c in bundle["data"]["courses"]]
    assert len(f8_courses) == 4
    restored = restore_schedules_by_id([["CS101", "CS102"]], bundle["data"]["courses"])
    assert len(restored[0]) == 2

    for rel_dir in LEGACY_MODULE_DIRS:
        target_dir = PROJECT_ROOT / rel_dir
        if target_dir.is_dir():
            for py_file in target_dir.glob("*.py"):
                source = py_file.read_text(encoding="utf-8")
                ast.parse(source, filename=str(py_file))

    for root_file in ("main.py", "general_fun.py", "f789_pipeline.py", "f7_scorer_adapter.py", "f789_benchmark.py", "f789_cli_view.py"):
        fp = PROJECT_ROOT / root_file
        if fp.is_file():
            ast.parse(fp.read_text(encoding="utf-8"), filename=str(fp))
