"""
Iteration 5C 全系統端到端推薦管線單元測試（成員 1：test_f789_pipeline.py）
相容放置於 tests/ 或 f789_tdd/01/*/，支援 pytest 與直接 python3 執行
"""

from contextlib import contextmanager
import copy
from pathlib import Path
import sys

CURRENT_DIR = Path(__file__).resolve().parent
PARENT_DIR = CURRENT_DIR.parent
for _p in (PARENT_DIR, CURRENT_DIR):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import f789_pipeline
from f789_pipeline import recommend_best_schedules


def _sample_courses_data() -> list[dict]:
    """模擬真實 data.json 課程結構（含趕課衝突與充裕轉場之候選選修）。"""
    return [
        {
            "course_id": "CS101",
            "course_name": "Python程式設計",
            "credits": 3,
            "teacher": "張教授",
            "member_limit": 50,
            "enrolled": 20,
            "class_time": ["12", "13"],
            "class_room": "一教101",
            "is_required": 1,
        },
        {
            "course_id": "EE101",
            "course_name": "基本電學（偏好評分高但趕課不及）",
            "credits": 3,
            "teacher": "劉教授",
            "member_limit": 50,
            "enrolled": 15,
            "class_time": ["14", "5A"],
            "class_room": "先鋒401",
            "is_required": 0,
        },
        {
            "course_id": "MS101",
            "course_name": "材料科學導論（鄰棟可準時抵達）",
            "credits": 3,
            "teacher": "林教授",
            "member_limit": 55,
            "enrolled": 18,
            "class_time": ["14", "15"],
            "class_room": "二教103",
            "is_required": 0,
        },
        {
            "course_id": "GE101",
            "course_name": "科技與社會",
            "credits": 3,
            "teacher": "楊教授",
            "member_limit": 40,
            "enrolled": 10,
            "class_time": ["32", "33"],
            "class_room": "共科111",
            "is_required": 0,
        },
    ]


def _sample_graph() -> dict:
    return {
        "第一教學大樓": {"第二教學大樓": 2, "共同科館": 5},
        "第二教學大樓": {"第一教學大樓": 2, "共同科館": 3},
        "共同科館": {"第一教學大樓": 5, "第二教學大樓": 3, "先鋒國際研發大樓": 12},
        "先鋒國際研發大樓": {"共同科館": 12},
    }


def _sample_room_map() -> dict:
    return {
        "一教101": "第一教學大樓",
        "二教103": "第二教學大樓",
        "共科111": "共同科館",
        "先鋒401": "先鋒國際研發大樓",
    }


@contextmanager
def _patched_pipeline_deps(**overrides):
    originals = {}
    for attr_name, new_fn in overrides.items():
        originals[attr_name] = getattr(f789_pipeline, attr_name)
        setattr(f789_pipeline, attr_name, new_fn)
    try:
        yield
    finally:
        for attr_name, old_fn in originals.items():
            setattr(f789_pipeline, attr_name, old_fn)


def _make_standard_stubs(captured: dict | None = None, timed_out: bool = False):
    record = captured if captured is not None else {}

    def stub_f8_search(candidate_courses, constraints, timeout_seconds=10.0):
        record["f8_courses"] = candidate_courses
        record["f8_constraints"] = constraints
        record["timeout_seconds"] = timeout_seconds
        return {
            "algorithm": "stub",
            "feasible_schedules": [
                ["CS101", "EE101"],
                ["CS101", "MS101"],
                ["CS101", "GE101"],
            ],
            "feasible_count": 3,
            "nodes_visited": 19,
            "elapsed_time": 0.0005,
            "timed_out": timed_out,
        }

    def stub_f9_filter(candidate_schedules, graph, room_map, check_travel=True):
        record["f9_filter_called"] = True
        valid = []
        for sched in candidate_schedules:
            ids = {c["course_id"] for c in sched}
            if "EE101" not in ids:
                valid.append(sched)
        return valid

    def stub_f9_check(schedule, graph, room_map):
        record["f9_check_calls"] = record.get("f9_check_calls", 0) + 1
        ids = {c["course_id"] for c in schedule}
        if "EE101" in ids:
            return {"is_feasible": False, "segments": [{"from_course": "CS101", "to_course": "EE101", "required_minutes": 17}], "conflicts": [{}]}
        return {"is_feasible": True, "segments": [{"from_course": "CS101", "to_course": "NEXT", "required_minutes": 2}], "conflicts": []}

    def stub_f9_summary(schedule_result):
        if not schedule_result["is_feasible"]:
            return "轉場警告：CS101 -> EE101 步行需 17 分鐘（超過課間 10 分鐘）"
        return "轉場順暢：所有相鄰課程步行時間皆充足（<= 10 分鐘）"

    def stub_f7_rank(feasible_schedules, preferences=None):
        record["f7_preferences"] = preferences
        pref_ids = set((preferences or {}).get("preferred_ids", []))
        scored = []
        for sched in feasible_schedules:
            ids = {c["course_id"] for c in sched}
            base = 80.0
            if "EE101" in ids:
                base = 95.0
            elif "MS101" in ids:
                base = 88.5
            elif "GE101" in ids:
                base = 82.0
            if ids & pref_ids:
                base += 2.0
            scored.append({
                "schedule": sched,
                "score": base,
                "metrics": {"total_credits": sum(c["credits"] for c in sched), "school_days": 2},
            })
        scored.sort(key=lambda x: -x["score"])
        return scored

    return {
        "backtracking_search": stub_f8_search,
        "exhaustive_search": stub_f8_search,
        "filter_schedules_by_travel_time": stub_f9_filter,
        "check_schedule_travel_time": stub_f9_check,
        "format_schedule_travel_summary": stub_f9_summary,
        "rank_schedules_with_preferences": stub_f7_rank,
    }


def _assert_raises_value_error(func, *args, **kwargs) -> None:
    try:
        func(*args, **kwargs)
    except ValueError:
        return
    raise AssertionError("預期拋出 ValueError，但未發生例外")


def test_course_and_constraint_mapping_to_f8_format():
    """驗證 data.json 原始課程與禁排時段正確映射為 F8 期望欄位且不污染原輸入。"""
    courses = _sample_courses_data()
    courses_snapshot = copy.deepcopy(courses)
    constraints = {
        "required_course_ids": ["CS101"],
        "min_credits": 6,
        "max_credits": 9,
        "forbidden_timeslots": ["11", (2, "A")],
    }
    constraints_snapshot = copy.deepcopy(constraints)
    captured = {}

    with _patched_pipeline_deps(**_make_standard_stubs(captured)):
        recommend_best_schedules(
            courses,
            constraints,
            {"preferred_ids": ["MS101"]},
            _sample_graph(),
            _sample_room_map(),
        )

    assert courses == courses_snapshot
    assert constraints == constraints_snapshot
    assert captured["f8_courses"][0] == {
        "course_id": "CS101",
        "name": "Python程式設計",
        "credits": 3,
        "is_required": True,
        "capacity": 50,
        "enrolled": 20,
        "timeslots": [(1, "2"), (1, "3")],
    }
    assert captured["f8_courses"][1]["is_required"] is False
    assert captured["f8_courses"][1]["timeslots"] == [(1, "4"), (5, "a")]
    assert captured["f8_constraints"]["forbidden_timeslots"] == [(1, "1"), (2, "a")]


def test_end_to_end_backtracking_with_travel_filter_and_ranking():
    """驗證啟用 F9 時，高分但趕課不及的 EE101 課表被淘汰，由次高分 MS101 課表遞補第 1 名。"""
    with _patched_pipeline_deps(**_make_standard_stubs()):
        res = recommend_best_schedules(
            _sample_courses_data(),
            {"required_course_ids": ["CS101"], "min_credits": 6, "max_credits": 9, "forbidden_timeslots": []},
            {"preferred_ids": ["MS101"]},
            _sample_graph(),
            _sample_room_map(),
            algorithm="backtracking",
            check_travel=True,
            top_k=5,
        )

    assert res["algorithm"] == "backtracking"
    assert res["check_travel"] is True
    assert res["raw_feasible_count"] == 3
    assert res["final_feasible_count"] == 2
    assert res["search_nodes"] == 19
    assert res["timed_out"] is False
    assert len(res["recommendations"]) == 2
    assert res["recommendations"][0]["rank"] == 1
    assert res["recommendations"][0]["score"] == 90.5
    assert [c["course_id"] for c in res["recommendations"][0]["courses"]] == ["CS101", "MS101"]
    assert "轉場順暢" in res["recommendations"][0]["travel_summary"]


def test_exhaustive_algorithm_dispatch():
    """驗證 algorithm='exhaustive' 正確分派至 exhaustive_search。"""
    called = {"which": None}
    stubs = _make_standard_stubs()
    orig_ex = stubs["exhaustive_search"]

    def ex_stub(courses, cons, timeout_seconds=10.0):
        called["which"] = "exhaustive"
        return orig_ex(courses, cons, timeout_seconds)

    stubs["exhaustive_search"] = ex_stub
    with _patched_pipeline_deps(**stubs):
        res = recommend_best_schedules(
            _sample_courses_data(),
            {"required_course_ids": ["CS101"], "min_credits": 6, "max_credits": 9},
            {},
            _sample_graph(),
            _sample_room_map(),
            algorithm="exhaustive",
        )
    assert called["which"] == "exhaustive"
    assert res["algorithm"] == "exhaustive"


def test_invalid_algorithm_raises_value_error():
    """驗證傳入非 'backtracking' 或 'exhaustive' 之演算法名稱時拋出 ValueError。"""
    for bad_algo in ("dfs", "bfs", "", "Backtracking", None):
        _assert_raises_value_error(
            recommend_best_schedules,
            _sample_courses_data(),
            {"required_course_ids": [], "min_credits": 0, "max_credits": 9},
            {},
            _sample_graph(),
            _sample_room_map(),
            algorithm=bad_algo,
        )


def test_invalid_timeout_or_top_k_raises_value_error():
    """驗證非法 timeout_seconds 或 top_k 參數拋出 ValueError。"""
    base_cons = {"required_course_ids": [], "min_credits": 0, "max_credits": 9}
    for bad_timeout in (0, -5, False, "10"):
        _assert_raises_value_error(
            recommend_best_schedules,
            _sample_courses_data(),
            base_cons,
            {},
            _sample_graph(),
            _sample_room_map(),
            timeout_seconds=bad_timeout,
        )
    for bad_topk in (-1, True, 2.5, "5"):
        _assert_raises_value_error(
            recommend_best_schedules,
            _sample_courses_data(),
            base_cons,
            {},
            _sample_graph(),
            _sample_room_map(),
            top_k=bad_topk,
        )


def test_check_travel_false_with_graph_skips_filter_but_attaches_summary():
    """驗證三態規則二：check_travel=False 且有地圖時，不淘汰趕課課表但仍附上轉場步行摘要。"""
    captured = {}
    with _patched_pipeline_deps(**_make_standard_stubs(captured)):
        res = recommend_best_schedules(
            _sample_courses_data(),
            {"required_course_ids": ["CS101"], "min_credits": 6, "max_credits": 9},
            {},
            _sample_graph(),
            _sample_room_map(),
            check_travel=False,
        )

    assert "f9_filter_called" not in captured
    assert res["raw_feasible_count"] == 3
    assert res["final_feasible_count"] == 3
    assert [c["course_id"] for c in res["recommendations"][0]["courses"]] == ["CS101", "EE101"]
    assert "轉場警告" in res["recommendations"][0]["travel_summary"]
    assert captured.get("f9_check_calls", 0) == 3


def test_empty_graph_fallback_mode_skips_f9_and_sets_notice():
    """驗證三態規則三（無地圖降級模式）：check_travel=False 且 graph={} 時不呼叫 F9 並回傳標準提示。"""
    captured = {}
    with _patched_pipeline_deps(**_make_standard_stubs(captured)):
        res = recommend_best_schedules(
            _sample_courses_data(),
            {"required_course_ids": ["CS101"], "min_credits": 6, "max_credits": 9},
            {},
            {},
            {},
            check_travel=False,
        )

    assert "f9_filter_called" not in captured
    assert captured.get("f9_check_calls", 0) == 0
    assert res["final_feasible_count"] == 3
    for rec in res["recommendations"]:
        assert rec["travel_summary"] == "未載入校園地圖，略過轉場時間計算"


def test_all_schedules_filtered_out_by_f9_returns_empty_recommendations():
    """驗證所有 F8 課表皆因趕課不及被 F9 剔除時，回傳 final_feasible_count=0 與空推薦清單。"""
    stubs = _make_standard_stubs()
    stubs["filter_schedules_by_travel_time"] = lambda scheds, g, r: []

    with _patched_pipeline_deps(**stubs):
        res = recommend_best_schedules(
            _sample_courses_data(),
            {"required_course_ids": ["CS101"], "min_credits": 6, "max_credits": 9},
            {},
            _sample_graph(),
            _sample_room_map(),
            check_travel=True,
        )

    assert res["raw_feasible_count"] == 3
    assert res["final_feasible_count"] == 0
    assert res["recommendations"] == []


def test_f8_no_feasible_schedule_returns_zero_counts():
    """驗證 F8 無任何可行解時安全回傳空清單且各計數為 0。"""
    stubs = _make_standard_stubs()
    stubs["backtracking_search"] = lambda c, cons, timeout_seconds=10.0: {
        "algorithm": "backtracking",
        "feasible_schedules": [],
        "feasible_count": 0,
        "nodes_visited": 7,
        "elapsed_time": 0.0001,
        "timed_out": False,
    }

    with _patched_pipeline_deps(**stubs):
        res = recommend_best_schedules(
            _sample_courses_data(),
            {"required_course_ids": ["CS101"], "min_credits": 15, "max_credits": 18},
            {},
            _sample_graph(),
            _sample_room_map(),
        )

    assert res["raw_feasible_count"] == 0
    assert res["final_feasible_count"] == 0
    assert res["search_nodes"] == 7
    assert res["recommendations"] == []


def test_f8_timeout_with_partial_schedules_preserves_flag_and_processes_results():
    """驗證 F8 超時但已有部分可行解時，仍送入 F9 過濾與 F7 排序並保留 timed_out=True。"""
    with _patched_pipeline_deps(**_make_standard_stubs(timed_out=True)):
        res = recommend_best_schedules(
            _sample_courses_data(),
            {"required_course_ids": ["CS101"], "min_credits": 6, "max_credits": 9},
            {},
            _sample_graph(),
            _sample_room_map(),
            timeout_seconds=0.05,
        )

    assert res["timed_out"] is True
    assert res["raw_feasible_count"] == 3
    assert res["final_feasible_count"] == 2
    assert len(res["recommendations"]) == 2


def test_top_k_truncation_and_rank_numbering():
    """驗證 top_k 截斷筆數與 1-based 名次編號，以及 top_k=0 邊界。"""
    with _patched_pipeline_deps(**_make_standard_stubs()):
        res_top2 = recommend_best_schedules(
            _sample_courses_data(),
            {"required_course_ids": ["CS101"], "min_credits": 6, "max_credits": 9},
            {},
            _sample_graph(),
            _sample_room_map(),
            check_travel=False,
            top_k=2,
        )
        res_top0 = recommend_best_schedules(
            _sample_courses_data(),
            {"required_course_ids": ["CS101"], "min_credits": 6, "max_credits": 9},
            {},
            _sample_graph(),
            _sample_room_map(),
            check_travel=False,
            top_k=0,
        )

    assert res_top2["final_feasible_count"] == 3
    assert len(res_top2["recommendations"]) == 2
    assert [r["rank"] for r in res_top2["recommendations"]] == [1, 2]
    assert res_top0["recommendations"] == []


def test_stage_times_and_elapsed_time_structure():
    """驗證回傳字典包含精確計時結構 stage_times（f8_search、f9_filter、f7_rank）與 elapsed_time。"""
    with _patched_pipeline_deps(**_make_standard_stubs()):
        res = recommend_best_schedules(
            _sample_courses_data(),
            {"required_course_ids": ["CS101"], "min_credits": 6, "max_credits": 9},
            {},
            _sample_graph(),
            _sample_room_map(),
        )

    assert isinstance(res["elapsed_time"], float) and res["elapsed_time"] >= 0.0
    st = res["stage_times"]
    assert set(st.keys()) == {"f8_search", "f9_filter", "f7_rank"}
    for k, val in st.items():
        assert isinstance(val, float) and val >= 0.0, f"{k} 耗時異常：{val}"


def test_restored_courses_preserve_original_data_json_fields():
    """驗證推薦結果中之 courses 完整保留原始 data.json 之 class_room、class_time、course_name 與 teacher。"""
    with _patched_pipeline_deps(**_make_standard_stubs()):
        res = recommend_best_schedules(
            _sample_courses_data(),
            {"required_course_ids": ["CS101"], "min_credits": 6, "max_credits": 9},
            {},
            _sample_graph(),
            _sample_room_map(),
        )

    for c in res["recommendations"][0]["courses"]:
        assert "class_room" in c
        assert "class_time" in c
        assert "course_name" in c
        assert "teacher" in c


def test_real_f8_and_f7_adapter_integration_if_available():
    """若專案環境存在真實 f8_backtracking 與 f7_scorer_adapter，驗證真實模組串接無誤。"""
    if f789_pipeline.backtracking_search is None or f789_pipeline.rank_schedules_with_preferences is None:
        return

    stubs = _make_standard_stubs()
    only_f9 = {
        "filter_schedules_by_travel_time": stubs["filter_schedules_by_travel_time"],
        "check_schedule_travel_time": stubs["check_schedule_travel_time"],
        "format_schedule_travel_summary": stubs["format_schedule_travel_summary"],
    }
    courses = _sample_courses_data()
    with _patched_pipeline_deps(**only_f9):
        res = recommend_best_schedules(
            courses,
            {"required_course_ids": ["CS101"], "credits_min": 6, "credits_max": 6, "unavailable_times": ["11"]},
            {"preferred_ids": ["MS101"]},
            _sample_graph(),
            _sample_room_map(),
            algorithm="backtracking",
            check_travel=True,
        )

    assert res["raw_feasible_count"] == 3
    assert res["final_feasible_count"] == 2
    assert [c["course_id"] for c in res["recommendations"][0]["courses"]] == ["CS101", "MS101"]


if __name__ == "__main__":
    test_funcs = [v for k, v in list(globals().items()) if k.startswith("test_") and callable(v)]
    passed = 0
    for fn in test_funcs:
        fn()
        passed += 1
    print(f"PASSED ({passed} passed, 0 failed / total {len(test_funcs)})")
