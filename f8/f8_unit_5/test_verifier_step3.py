# import verifier_step2 as test 
import verifier_step3 as test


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


# --- 第 3 輪新增：超時情境下的差集輸出與子集一致性判定 ---
def test_exhaustive_timeout_valid_subset_with_diffs():
    """僅窮舉超時，已找到的解為回溯解子集 -> is_consistent=True，且 only_in_backtracking 列出窮舉漏算的解。"""
    ex = _make_result("exhaustive", [["CS101"]], timed_out=True)
    bt = _make_result("backtracking", [["CS101"], ["CS102"]], timed_out=False)

    res = test.verify_consistency(ex, bt)
    assert res["status"] == "partial_due_to_timeout"
    assert res["is_consistent"] is True
    assert res["only_in_exhaustive"] == []
    assert res["only_in_backtracking"] == [["CS102"]]


def test_exhaustive_timeout_invalid_extra_solution():
    """僅窮舉超時，但出現回溯完整跑完卻沒有的異常解 -> is_consistent=False，only_in_exhaustive 抓出異常解。"""
    ex = _make_result("exhaustive", [["CS101"], ["BAD999"]], timed_out=True)
    bt = _make_result("backtracking", [["CS101"], ["CS102"]], timed_out=False)

    res = test.verify_consistency(ex, bt)
    assert res["status"] == "partial_due_to_timeout"
    assert res["is_consistent"] is False
    assert res["only_in_exhaustive"] == [["BAD999"]]
    assert res["only_in_backtracking"] == [["CS102"]]


def test_backtracking_timeout_valid_subset_with_diffs():
    """僅回溯超時，已找到的解為窮舉解子集 -> is_consistent=True，且 only_in_exhaustive 列出回溯漏算的解。"""
    ex = _make_result("exhaustive", [["CS101"], ["CS102"]], timed_out=False)
    bt = _make_result("backtracking", [["CS102"]], timed_out=True)

    res = test.verify_consistency(ex, bt)
    assert res["status"] == "partial_due_to_timeout"
    assert res["is_consistent"] is True
    assert res["only_in_exhaustive"] == [["CS101"]]
    assert res["only_in_backtracking"] == []


def test_both_timed_out_outputs_both_diffs():
    """雙方皆超時 -> status='partial_due_to_timeout', is_consistent=True，且如實回傳雙方差集供檢視。"""
    ex = _make_result("exhaustive", [["CS101"]], timed_out=True)
    bt = _make_result("backtracking", [["CS102"]], timed_out=True)

    res = test.verify_consistency(ex, bt)
    assert res["status"] == "partial_due_to_timeout"
    assert res["is_consistent"] is True
    assert res["only_in_exhaustive"] == [["CS101"]]
    assert res["only_in_backtracking"] == [["CS102"]]

def test_multi_schedules_multi_courses_complex_diff():
    """綜合情境：無超時、多張課表且每張含多門課程（順序打亂且含重複），驗證正規化與差集雙向排序穩定性。"""
    ex = _make_result(
        "exhaustive",
        [
            ["PHY101", "CS102", "CS101"],               # 與 bt 第 2 組相同，但順序全亂
            ["CS101", "CS102", "PHY101"],               # ex 內部重複課表，應被去重
            ["ENG102", "MATH101", "CS101"],             # 僅 ex 有 -> 排序後 ["CS101", "ENG102", "MATH101"]
            ["BIO101", "CHEM101", "CS101"],             # 僅 ex 有 -> 排序後 ["BIO101", "CHEM101", "CS101"]
        ],
        timed_out=False,
    )
    bt = _make_result(
        "backtracking",
        [
            ["EE101", "CS102", "MATH101"],              # 僅 bt 有 -> 排序後 ["CS102", "EE101", "MATH101"]
            ["CS101", "CS102", "PHY101"],               # 與 ex 共同擁有的合法課表
            ["STAT101", "CS101", "ECON101"],            # 僅 bt 有 -> 排序後 ["CS101", "ECON101", "STAT101"]
        ],
        timed_out=False,
    )

    res = test.verify_consistency(ex, bt)
    assert res["status"] == "mismatch"
    assert res["is_consistent"] is False
    # 驗證外層課表清單與內層課程代號皆依字典序穩定排列
    assert res["only_in_exhaustive"] == [
        ["BIO101", "CHEM101", "CS101"],
        ["CS101", "ENG102", "MATH101"],
    ]
    assert res["only_in_backtracking"] == [
        ["CS101", "ECON101", "STAT101"],
        ["CS102", "EE101", "MATH101"],
    ]