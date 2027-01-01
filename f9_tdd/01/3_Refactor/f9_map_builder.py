"""
F9 校園地圖建立與架構驗證模組（成員 1）
狀態：Refactor（抽離路徑解析、建築物節點驗證與雙向路線寫入輔助純函式，無全域可變狀態）
"""

import json
import os
from pathlib import Path


def _resolve_map_path(map_path: str | os.PathLike) -> Path:
    """解析地圖檔案路徑；若使用預設檔名且當前目錄不存在，自動向上查找專案根目錄或 f9/。"""
    if not isinstance(map_path, (str, os.PathLike)) or str(map_path).strip() == "":
        raise ValueError("map_path 必須為非空路徑字串")

    target_path = Path(map_path)
    if target_path.exists() or str(map_path) != "campus_map.json":
        return target_path

    module_dir = Path(__file__).resolve().parent
    for ancestor in (module_dir, *module_dir.parents):
        for candidate in (ancestor / "campus_map.json", ancestor / "f9" / "campus_map.json"):
            if candidate.exists():
                return candidate
    return target_path


def _load_map_payload(target_path: Path) -> dict:
    """讀取並驗證地圖 JSON 頂層結構。"""
    with open(target_path, "r", encoding="utf-8") as f:
        payload = json.load(f)

    if not isinstance(payload, dict):
        raise ValueError("地圖資料根節點必須為 dict")
    if "buildings" not in payload or "routes" not in payload:
        raise ValueError("地圖資料缺少 buildings 或 routes 必要欄位")
    return payload


def _init_building_nodes(buildings: list) -> dict[str, dict[str, int]]:
    """驗證建築物清單並初始化鄰接表（孤立建築物保留空字典）。"""
    if not isinstance(buildings, list) or len(buildings) == 0:
        raise ValueError("buildings 必須為非空串列")

    graph: dict[str, dict[str, int]] = {}
    for name in buildings:
        if not isinstance(name, str) or name.strip() == "":
            raise ValueError("建築物名稱必須為非空字串")
        if name in graph:
            raise ValueError(f"重複定義的建築物節點：{name}")
        graph[name] = {}
    return graph


def _add_bidirectional_route(graph: dict[str, dict[str, int]], route: dict) -> None:
    """驗證單筆路線資料並寫入雙向鄰接邊。"""
    if not isinstance(route, dict):
        raise ValueError("每筆路線資料必須為 dict")
    for key in ("from", "to", "minutes"):
        if key not in route:
            raise ValueError(f"路線資料缺少必要欄位：{key}")

    start_node = route["from"]
    end_node = route["to"]
    minutes = route["minutes"]

    if not isinstance(start_node, str) or not isinstance(end_node, str):
        raise ValueError("路線起終點名稱必須為字串")
    if start_node not in graph or end_node not in graph:
        raise ValueError(f"路線引用未在 buildings 定義之節點：{start_node} <-> {end_node}")
    if start_node == end_node:
        raise ValueError(f"路線起終點不得為同一棟建築物：{start_node}")
    if isinstance(minutes, bool) or not isinstance(minutes, int) or minutes <= 0:
        raise ValueError(f"路線步行分鐘數必須為正整數，收到：{minutes!r}")
    if end_node in graph[start_node] and graph[start_node][end_node] != minutes:
        raise ValueError(f"重複路線權重不一致：{start_node} <-> {end_node}")

    graph[start_node][end_node] = minutes
    graph[end_node][start_node] = minutes


def build_campus_graph(map_path: str = "campus_map.json") -> dict[str, dict[str, int]]:
    """讀取 campus_map.json 並建構雙向無向加權鄰接表 dict[str, dict[str, int]]。"""
    target_path = _resolve_map_path(map_path)
    payload = _load_map_payload(target_path)

    routes = payload["routes"]
    if not isinstance(routes, list):
        raise ValueError("routes 必須為串列")

    graph = _init_building_nodes(payload["buildings"])
    for route in routes:
        _add_bidirectional_route(graph, route)
    return graph


def load_campus_graph(map_path: str = "campus_map.json") -> dict[str, dict[str, int]]:
    """Iteration 5C（W13）相容介面：讀取校園地圖並回傳雙向鄰接表。"""
    return build_campus_graph(map_path)
