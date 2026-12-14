# import verifier_step0 as test 
import verifier_step1 as test

def _make_result(algorithm: str, schedules: list[list[str]], timed_out: bool) -> dict:
    """快速建立符合 F8 共同契約的假 SearchResult 字典。"""
    return {
        "algorithm": algorithm,
        "feasible_schedules": schedules,
        "feasible_count": len(schedules),
        "nodes_visited": 100,
        "elapsed_time": 0.01,
        "timed_out": timed_out,
    }


def test_status_matched_when_both_not_timed_out():
    """情況 1：(False, False) 雙方皆未超時且解相同 -> status 為 matched。"""
    ex = _make_result("exhaustive", [["CS101"]], timed_out=False)
    bt = _make_result("backtracking", [["CS101"]], timed_out=False)

    res = test.verify_consistency(ex, bt)
    assert isinstance(res, dict)
    assert res["status"] == "matched"


def test_status_mismatch_when_schedules_differ():
    """無超時但雙方解集合不同 -> status 為 mismatch。"""
    ex = _make_result("exhaustive", [["CS101"], ["CS102"]], timed_out=False)
    bt = _make_result("backtracking", [["CS101"], ["EE101"]], timed_out=False)

    res = test.verify_consistency(ex, bt)
    assert res["status"] == "mismatch"

def test_status_when_only_exhaustive_timed_out():
    """情況 2：(True, False) 僅窮舉超時 -> status 為 partial_due_to_timeout。"""
    ex = _make_result("exhaustive", [], timed_out=True)
    bt = _make_result("backtracking", [["CS101"]], timed_out=False)

    res = test.verify_consistency(ex, bt)
    assert res["status"] == "partial_due_to_timeout"


def test_status_when_only_backtracking_timed_out():
    """情況 3：(False, True) 僅回溯超時 -> status 為 partial_due_to_timeout。"""
    ex = _make_result("exhaustive", [["CS101"]], timed_out=False)
    bt = _make_result("backtracking", [], timed_out=True)

    res = test.verify_consistency(ex, bt)
    assert res["status"] == "partial_due_to_timeout"


def test_status_when_both_timed_out():
    """情況 4：(True, True) 雙方皆超時 -> status 為 partial_due_to_timeout。"""
    ex = _make_result("exhaustive", [], timed_out=True)
    bt = _make_result("backtracking", [], timed_out=True)

    res = test.verify_consistency(ex, bt)
    assert res["status"] == "partial_due_to_timeout"