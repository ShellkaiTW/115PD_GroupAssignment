# import verifier_step1 as test 
import verifier_step2 as test

def _make_result(algorithm: str, schedules: list[list[str]], timed_out: bool = False) -> dict:
    """快速建立符合 F8 共同契約的假 SearchResult 字典。"""
    return {
        "algorithm": algorithm,
        "feasible_schedules": schedules,
        "feasible_count": len(schedules),
        "nodes_visited": 100,
        "elapsed_time": 0.01,
        "timed_out": timed_out,
    }


# ==========================================
# 1. 原封不動保留 Step 1 的 4 個 status 測試
# ==========================================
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

# ==========================================
# 2. Step 2 新增：is_consistent 四種判斷規則
# ==========================================

def test_is_consistent_true_when_both_finished_and_matched():
    """規則 1：無超時且課表順序不同、含重複課表，去重後集合一致 -> is_consistent 為 True。"""
    ex = _make_result("exhaustive", [["CS102", "CS101"], ["CS101", "CS102"]], timed_out=False)
    bt = _make_result("backtracking", [["CS101", "CS102"]], timed_out=False)

    res = test.verify_consistency(ex, bt)
    assert res["status"] == "matched"
    assert res["is_consistent"] is True


def test_is_consistent_false_when_both_finished_and_mismatch():
    """規則 2：無超時且解集合不一致 -> is_consistent 為 False。"""
    ex = _make_result("exhaustive", [["CS101"]], timed_out=False)
    bt = _make_result("backtracking", [["CS102"]], timed_out=False)

    res = test.verify_consistency(ex, bt)
    assert res["status"] == "mismatch"
    assert res["is_consistent"] is False


def test_is_consistent_true_when_single_timeout_is_subset():
    """規則 3a：單方超時且已找出之解為未超時方之子集 -> is_consistent 為 True。"""
    ex = _make_result("exhaustive", [["CS101"]], timed_out=True)
    bt = _make_result("backtracking", [["CS101"], ["CS102"]], timed_out=False)

    res = test.verify_consistency(ex, bt)
    assert res["is_consistent"] is True
    assert res["status"] == "partial_due_to_timeout"


def test_is_consistent_false_when_single_timeout_not_subset():
    """規則 3b：單方超時但出現未超時方沒有的異常解（非子集） -> is_consistent 為 False。"""
    ex = _make_result("exhaustive", [["CS101"], ["BAD999"]], timed_out=True)
    bt = _make_result("backtracking", [["CS101"], ["CS102"]], timed_out=False)

    res = test.verify_consistency(ex, bt)
    assert res["is_consistent"] is False
    assert res["status"] == "partial_due_to_timeout"


def test_is_consistent_true_when_both_timed_out():
    """規則 4：雙方皆超時 -> is_consistent 為 True。"""
    ex = _make_result("exhaustive", [["CS101"]], timed_out=True)
    bt = _make_result("backtracking", [["CS102"]], timed_out=True)

    res = test.verify_consistency(ex, bt)
    assert res["is_consistent"] is True
    assert res["status"] == "partial_due_to_timeout"