# import verifier_step1 as test 
import verifier_step2 as test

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


# --- 保留 Step 1 的三種超時情境（驗證舊功能不退化） ---
def test_status_when_only_exhaustive_timed_out():
    ex = _make_result("exhaustive", [], timed_out=True)
    bt = _make_result("backtracking", [["CS101"]], timed_out=False)

    res = test.verify_consistency(ex, bt)
    assert res["status"] == "partial_due_to_timeout"


def test_status_when_only_backtracking_timed_out():
    ex = _make_result("exhaustive", [["CS101"]], timed_out=False)
    bt = _make_result("backtracking", [], timed_out=True)

    res = test.verify_consistency(ex, bt)
    assert res["status"] == "partial_due_to_timeout"


def test_status_when_both_timed_out():
    ex = _make_result("exhaustive", [], timed_out=True)
    bt = _make_result("backtracking", [], timed_out=True)

    res = test.verify_consistency(ex, bt)
    assert res["status"] == "partial_due_to_timeout"


# --- Step 2 新增：雙方皆未超時下的 matched（含順序不同與重複去重）與 mismatch 情境 ---
def test_status_matched_with_different_order_and_duplicates():
    """無超時，課表內容相同但內部順序不同且含重複項 -> 正規化後判定 status 為 matched。"""
    ex = _make_result("exhaustive", [["CS102", "CS101"], ["CS101", "CS102"], ["MATH101"]], timed_out=False)
    bt = _make_result("backtracking", [["MATH101"], ["CS101", "CS102"]], timed_out=False)

    res = test.verify_consistency(ex, bt)
    assert res["status"] == "matched"


def test_status_matched_when_both_empty():
    """無超時，雙方皆無可行解（空清單 []）-> status 為 matched。"""
    ex = _make_result("exhaustive", [], timed_out=False)
    bt = _make_result("backtracking", [], timed_out=False)

    res = test.verify_consistency(ex, bt)
    assert res["status"] == "matched"


def test_status_mismatch_when_schedules_differ():
    """無超時，雙方整理後的可行解集合不同 -> status 為 mismatch。"""
    ex = _make_result("exhaustive", [["CS101"], ["CS102"]], timed_out=False)
    bt = _make_result("backtracking", [["CS101"], ["EE101"]], timed_out=False)

    res = test.verify_consistency(ex, bt)
    assert res["status"] == "mismatch"