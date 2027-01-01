"""
F9 校園地圖建立與架構驗證模組單元測試（成員 1）
待測函式：build_campus_graph / load_campus_graph
相容放置於 f9/tests/ 或 f9_tdd/01/*/，支援 pytest 與直接 python3 執行
"""

import json
import sys
import tempfile
from pathlib import Path

CURRENT_DIR = Path(__file__).resolve().parent
PARENT_DIR = CURRENT_DIR.parent
for _p in (PARENT_DIR, CURRENT_DIR):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from f9_map_builder import build_campus_graph, load_campus_graph


def _write_temp_json(content_str: str) -> Path:
    tmp = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8")
    tmp.write(content_str)
    tmp.close()
    return Path(tmp.name)


def _assert_raises_value_error(func, *args) -> None:
    try:
        func(*args)
    except ValueError:
        return
    raise AssertionError(f"預期拋出 ValueError，但未拋出例外：args={args!r}")


def test_default_campus_map_meets_minimum_spec():
    """驗證預設 campus_map.json 至少包含 10 棟建築物與 15 條雙向路線。"""
    graph = build_campus_graph()
    assert isinstance(graph, dict)
    assert len(graph) >= 10

    undirected_edges = set()
    for u, neighbors in graph.items():
        assert isinstance(neighbors, dict)
        for v, w in neighbors.items():
            assert isinstance(w, int) and not isinstance(w, bool)
            assert w > 0
            undirected_edges.add(tuple(sorted((u, v))))

    assert len(undirected_edges) >= 15


def test_default_campus_map_aligns_with_data_json_buildings():
    """驗證預設地圖涵蓋 data.json 大樓名稱及團隊測試常用別名。"""
    graph = build_campus_graph()
    expected_buildings = [
        "第一教學大樓",
        "第二教學大樓",
        "第三教學大樓",
        "第四教學大樓",
        "第六教學大樓",
        "共同科館",
        "綜合科館",
        "宏裕科技研究大樓(科研大樓)",
        "分子科學與工程館",
        "中正館(學生活動中心)",
        "圖書館",
        "分子科學館",
        "學生活動中心",
    ]
    for name in expected_buildings:
        assert name in graph, f"缺少建築物節點：{name}"


def test_bidirectional_edges_symmetric():
    """驗證所有路線皆自動補齊雙向對稱權重 graph[u][v] == graph[v][u]。"""
    payload = {
        "buildings": ["第一教學大樓", "第二教學大樓", "共同科館"],
        "routes": [
            {"from": "第一教學大樓", "to": "第二教學大樓", "minutes": 3},
            {"from": "第二教學大樓", "to": "共同科館", "minutes": 4},
        ],
    }
    path = _write_temp_json(json.dumps(payload, ensure_ascii=False))
    try:
        graph = build_campus_graph(str(path))
        assert graph["第一教學大樓"]["第二教學大樓"] == 3
        assert graph["第二教學大樓"]["第一教學大樓"] == 3
        assert graph["第二教學大樓"]["共同科館"] == 4
        assert graph["共同科館"]["第二教學大樓"] == 4
    finally:
        path.unlink(missing_ok=True)


def test_isolated_building_preserved_as_empty_dict():
    """驗證無任何連接路線的孤立建築物仍保留於鄰接表並設為空字典 {}。"""
    payload = {
        "buildings": ["第一教學大樓", "第二教學大樓", "中正館(學生活動中心)"],
        "routes": [{"from": "第一教學大樓", "to": "第二教學大樓", "minutes": 3}],
    }
    path = _write_temp_json(json.dumps(payload, ensure_ascii=False))
    try:
        graph = build_campus_graph(str(path))
        assert "中正館(學生活動中心)" in graph
        assert graph["中正館(學生活動中心)"] == {}
    finally:
        path.unlink(missing_ok=True)


def test_load_campus_graph_alias_matches_build():
    """驗證 W13 相容別名 load_campus_graph 與 build_campus_graph 輸出完全一致。"""
    g1 = build_campus_graph()
    g2 = load_campus_graph()
    assert isinstance(g1, dict)
    assert g1 == g2


def test_negative_or_zero_minutes_raises_value_error():
    """驗證 minutes <= 0（零或負權重）時拋出 ValueError。"""
    for bad_minutes in (0, -1, -10):
        payload = {
            "buildings": ["A棟", "B棟"],
            "routes": [{"from": "A棟", "to": "B棟", "minutes": bad_minutes}],
        }
        path = _write_temp_json(json.dumps(payload, ensure_ascii=False))
        try:
            _assert_raises_value_error(build_campus_graph, str(path))
        finally:
            path.unlink(missing_ok=True)


def test_non_integer_or_bool_minutes_raises_value_error():
    """驗證 minutes 為 bool、浮點數、字串或 None 時拋出 ValueError。"""
    for bad_minutes in (True, False, 3.5, "4", None):
        payload = {
            "buildings": ["A棟", "B棟"],
            "routes": [{"from": "A棟", "to": "B棟", "minutes": bad_minutes}],
        }
        path = _write_temp_json(json.dumps(payload, ensure_ascii=False))
        try:
            _assert_raises_value_error(build_campus_graph, str(path))
        finally:
            path.unlink(missing_ok=True)


def test_undefined_from_or_to_building_raises_value_error():
    """驗證 routes 引用未在 buildings 定義之節點時拋出 ValueError。"""
    for frm, to in (("未定義大樓", "B棟"), ("A棟", "幽靈大樓")):
        payload = {
            "buildings": ["A棟", "B棟"],
            "routes": [{"from": frm, "to": to, "minutes": 5}],
        }
        path = _write_temp_json(json.dumps(payload, ensure_ascii=False))
        try:
            _assert_raises_value_error(build_campus_graph, str(path))
        finally:
            path.unlink(missing_ok=True)


def test_missing_top_level_keys_or_non_dict_root_raises_value_error():
    """驗證缺少 buildings / routes 或根節點非 dict 時拋出 ValueError。"""
    for item in (["A棟", "B棟"], {"buildings": ["A棟", "B棟"]}, {"routes": []}):
        path = _write_temp_json(json.dumps(item, ensure_ascii=False))
        try:
            _assert_raises_value_error(build_campus_graph, str(path))
        finally:
            path.unlink(missing_ok=True)


def test_empty_or_invalid_buildings_list_raises_value_error():
    """驗證空 buildings、空字串名稱、非字串或重複建築物名稱時拋出 ValueError。"""
    for b_list in ([], [""], ["   "], [123], ["A棟", "A棟"]):
        payload = {"buildings": b_list, "routes": []}
        path = _write_temp_json(json.dumps(payload, ensure_ascii=False))
        try:
            _assert_raises_value_error(build_campus_graph, str(path))
        finally:
            path.unlink(missing_ok=True)


def test_malformed_route_entry_raises_value_error():
    """驗證路線項目非 dict 或缺少 from / to / minutes 欄位時拋出 ValueError。"""
    bad_routes = [
        ["A棟", "B棟", 3],
        [{"from": "A棟", "to": "B棟"}],
        [{"from": "A棟", "minutes": 3}],
        [{"to": "B棟", "minutes": 3}],
    ]
    for r_list in bad_routes:
        payload = {"buildings": ["A棟", "B棟"], "routes": r_list}
        path = _write_temp_json(json.dumps(payload, ensure_ascii=False))
        try:
            _assert_raises_value_error(build_campus_graph, str(path))
        finally:
            path.unlink(missing_ok=True)


def test_self_loop_route_raises_value_error():
    """驗證同棟建築物自迴圈路線（from == to）拋出 ValueError。"""
    payload = {
        "buildings": ["A棟", "B棟"],
        "routes": [{"from": "A棟", "to": "A棟", "minutes": 2}],
    }
    path = _write_temp_json(json.dumps(payload, ensure_ascii=False))
    try:
        _assert_raises_value_error(build_campus_graph, str(path))
    finally:
        path.unlink(missing_ok=True)


def test_conflicting_duplicate_route_weight_raises_value_error():
    """驗證同一對建築物重複定義不同分鐘數時拋出 ValueError，相同分鐘數則允許。"""
    conflict_payload = {
        "buildings": ["A棟", "B棟"],
        "routes": [
            {"from": "A棟", "to": "B棟", "minutes": 3},
            {"from": "B棟", "to": "A棟", "minutes": 7},
        ],
    }
    p1 = _write_temp_json(json.dumps(conflict_payload, ensure_ascii=False))
    try:
        _assert_raises_value_error(build_campus_graph, str(p1))
    finally:
        p1.unlink(missing_ok=True)

    same_payload = {
        "buildings": ["A棟", "B棟"],
        "routes": [
            {"from": "A棟", "to": "B棟", "minutes": 3},
            {"from": "B棟", "to": "A棟", "minutes": 3},
        ],
    }
    p2 = _write_temp_json(json.dumps(same_payload, ensure_ascii=False))
    try:
        g = build_campus_graph(str(p2))
        assert g["A棟"]["B棟"] == 3
    finally:
        p2.unlink(missing_ok=True)


def test_invalid_json_text_raises_value_error():
    """驗證損毀之 JSON 文字拋出 ValueError。"""
    path = _write_temp_json("{ invalid json ")
    try:
        _assert_raises_value_error(build_campus_graph, str(path))
    finally:
        path.unlink(missing_ok=True)


if __name__ == "__main__":
    test_funcs = [v for k, v in list(globals().items()) if k.startswith("test_") and callable(v)]
    passed = 0
    for fn in test_funcs:
        fn()
        passed += 1
    print(f"PASSED ({passed} passed, 0 failed / total {len(test_funcs)})")
