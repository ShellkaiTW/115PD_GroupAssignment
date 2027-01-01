"""
F9 校園地圖建立與架構驗證模組（成員 1）
狀態：Green（最小可行實作，通過格式檢驗與雙向鄰接表建構測試）
"""

import json
import os
from pathlib import Path


def build_campus_graph(map_path: str = "campus_map.json") -> dict[str, dict[str, int]]:
    """讀取校園地圖 JSON 檔並建構雙向無向加權鄰接表。"""
    if not isinstance(map_path, (str, os.PathLike)) or str(map_path).strip() == "":
        raise ValueError("map_path 必須為非空路徑字串")

    target_path = Path(map_path)
    if not target_path.exists() and str(map_path) == "campus_map.json":
        here = Path(__file__).resolve().parent
        for anc in (here, *here.parents):
            for cand in (anc / "campus_map.json", anc / "f9" / "campus_map.json"):
                if cand.exists():
                    target_path = cand
                    break
            if target_path.exists():
                break

    with open(target_path, "r", encoding="utf-8") as f:
        raw_data = json.load(f)

    if not isinstance(raw_data, dict):
        raise ValueError("地圖資料根節點必須為 dict")
    if "buildings" not in raw_data or "routes" not in raw_data:
        raise ValueError("地圖資料缺少 buildings 或 routes 欄位")

    buildings = raw_data["buildings"]
    routes = raw_data["routes"]

    if not isinstance(buildings, list) or len(buildings) == 0:
        raise ValueError("buildings 必須為非空串列")
    if not isinstance(routes, list):
        raise ValueError("routes 必須為串列")

    graph: dict[str, dict[str, int]] = {}
    for bldg in buildings:
        if not isinstance(bldg, str) or bldg.strip() == "":
            raise ValueError("建築物名稱必須為非空字串")
        if bldg in graph:
            raise ValueError(f"重複定義的建築物節點：{bldg}")
        graph[bldg] = {}

    for route in routes:
        if not isinstance(route, dict):
            raise ValueError("每筆路線資料必須為 dict")
        if "from" not in route or "to" not in route or "minutes" not in route:
            raise ValueError("路線資料缺少 from、to 或 minutes 欄位")

        u = route["from"]
        v = route["to"]
        minutes = route["minutes"]

        if not isinstance(u, str) or not isinstance(v, str):
            raise ValueError("路線起終點名稱必須為字串")
        if u not in graph or v not in graph:
            raise ValueError(f"路線引用未在 buildings 定義之節點：{u} -> {v}")
        if u == v:
            raise ValueError(f"路線起終點不得為同一棟建築物：{u}")
        if isinstance(minutes, bool) or not isinstance(minutes, int) or minutes <= 0:
            raise ValueError(f"路線步行分鐘數必須為正整數：{minutes}")
        if v in graph[u] and graph[u][v] != minutes:
            raise ValueError(f"重複路線權重不一致：{u} <-> {v}")

        graph[u][v] = minutes
        graph[v][u] = minutes

    return graph


def load_campus_graph(map_path: str = "campus_map.json") -> dict[str, dict[str, int]]:
    """Iteration 5C 相容別名：轉呼 build_campus_graph。"""
    return build_campus_graph(map_path)
