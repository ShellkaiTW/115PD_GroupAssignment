import importlib.util
import sys
from pathlib import Path

CURRENT_DIR = Path(__file__).resolve().parent
if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))
if (CURRENT_DIR.parent / "f8").exists() and str(CURRENT_DIR.parent / "f8") not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR.parent / "f8"))

_MODULE_NAME = f"f8_benchmark_{CURRENT_DIR.name}"
_SPEC = importlib.util.spec_from_file_location(_MODULE_NAME, CURRENT_DIR / "f8_benchmark.py")
f8_benchmark = importlib.util.module_from_spec(_SPEC)
sys.modules[_MODULE_NAME] = f8_benchmark
_SPEC.loader.exec_module(f8_benchmark)

run_f8_benchmark = f8_benchmark.run_f8_benchmark
format_benchmark_report = f8_benchmark.format_benchmark_report


EXPECTED_ROW_KEYS = {
    "num_candidates",
    "exhaustive_nodes",
    "exhaustive_time",
    "exhaustive_count",
    "exhaustive_timed_out",
    "backtracking_nodes",
    "backtracking_time",
    "backtracking_count",
    "backtracking_timed_out",
    "speedup",
    "is_consistent",
    "consistency_status",
}


def test_format_benchmark_report_normal():
    rows = [
        {
            "num_candidates": 8,
            "exhaustive_nodes": 256,
            "exhaustive_time": 0.0050,
            "exhaustive_count": 3,
            "exhaustive_timed_out": False,
            "backtracking_nodes": 32,
            "backtracking_time": 0.0004,
            "backtracking_count": 3,
            "backtracking_timed_out": False,
            "speedup": 12.5,
            "is_consistent": True,
            "consistency_status": "matched",
        }
    ]

    report = format_benchmark_report(rows)

    assert isinstance(report, str)
    for header in ["候選課程數", "窮舉節點數", "窮舉時間(秒)", "回溯節點數", "回溯時間(秒)", "可行解數", "加速比", "一致性狀態"]:
        assert header in report
    assert "| 8 |" in report
    assert "256" in report
    assert "32" in report
    assert "12.5x" in report
    assert "matched" in report


def test_format_benchmark_report_timeout():
    rows = [
        {
            "num_candidates": 16,
            "exhaustive_nodes": 40000,
            "exhaustive_time": 10.0,
            "exhaustive_count": 1,
            "exhaustive_timed_out": True,
            "backtracking_nodes": 180,
            "backtracking_time": 0.0020,
            "backtracking_count": 4,
            "backtracking_timed_out": False,
            "speedup": None,
            "is_consistent": True,
            "consistency_status": "partial_due_to_timeout",
        }
    ]

    report = format_benchmark_report(rows)

    assert ">10.0s (超時未完成)" in report
    assert "N/A" in report
    assert "partial_due_to_timeout" in report


def test_format_benchmark_report_empty():
    report = format_benchmark_report([])

    assert isinstance(report, str)
    assert len(report.strip()) > 0


def test_run_f8_benchmark_invalid_params():
    for bad_timeout in [0, 0.0, -5.0]:
        try:
            run_f8_benchmark(dataset_sizes=[8], timeout_seconds=bad_timeout)
            assert False
        except ValueError:
            pass

    try:
        run_f8_benchmark(dataset_sizes=[], timeout_seconds=5.0)
        assert False
    except ValueError:
        pass


def test_run_f8_benchmark_unit_and_integration():
    orig_gen = f8_benchmark.generate_f8_dataset
    orig_ex = f8_benchmark.exhaustive_search
    orig_bt = f8_benchmark.backtracking_search
    orig_ver = f8_benchmark.verify_consistency

    try:
        f8_benchmark.generate_f8_dataset = lambda size: (
            [{"course_id": f"C{i}"} for i in range(size)],
            {"required_course_ids": []},
        )
        f8_benchmark.exhaustive_search = lambda courses, constraints, timeout_seconds=10.0: {
            "algorithm": "exhaustive",
            "feasible_schedules": [["C0"]],
            "feasible_count": 1,
            "nodes_visited": 256,
            "elapsed_time": 0.0200,
            "timed_out": False,
        }
        f8_benchmark.backtracking_search = lambda courses, constraints, timeout_seconds=10.0: {
            "algorithm": "backtracking",
            "feasible_schedules": [["C0"]],
            "feasible_count": 1,
            "nodes_visited": 24,
            "elapsed_time": 0.0020,
            "timed_out": False,
        }
        f8_benchmark.verify_consistency = lambda ex_res, bt_res: {
            "is_consistent": True,
            "status": "matched",
            "only_in_exhaustive": [],
            "only_in_backtracking": [],
        }

        results = run_f8_benchmark(dataset_sizes=[8], timeout_seconds=5.0)
        assert len(results) == 1
        row = results[0]
        assert set(row.keys()) == EXPECTED_ROW_KEYS
        assert row["num_candidates"] == 8
        assert row["speedup"] == 10.0
        assert row["is_consistent"] is True
        assert row["consistency_status"] == "matched"
    finally:
        f8_benchmark.generate_f8_dataset = orig_gen
        f8_benchmark.exhaustive_search = orig_ex
        f8_benchmark.backtracking_search = orig_bt
        f8_benchmark.verify_consistency = orig_ver

    if (
        f8_benchmark.generate_f8_dataset is not None
        and f8_benchmark.exhaustive_search is not None
        and f8_benchmark.backtracking_search is not None
        and f8_benchmark.verify_consistency is not None
    ):
        real_results = run_f8_benchmark(timeout_seconds=10.0)
        assert len(real_results) == 3
        assert [r["num_candidates"] for r in real_results] == [8, 12, 16]
        for r in real_results:
            assert set(r.keys()) == EXPECTED_ROW_KEYS
            assert r["exhaustive_nodes"] >= r["backtracking_nodes"]
            assert isinstance(r["is_consistent"], bool)
