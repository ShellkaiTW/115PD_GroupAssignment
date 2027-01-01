"""
F9 校園地圖建立與架構驗證模組（成員 1）
狀態：Red（僅定義函式介面骨架，尚未實作邏輯）
"""


def build_campus_graph(map_path: str = "campus_map.json") -> dict[str, dict[str, int]]:
    """讀取校園地圖 JSON 檔並建構雙向無向加權鄰接表。"""
    pass


def load_campus_graph(map_path: str = "campus_map.json") -> dict[str, dict[str, int]]:
    """Iteration 5C 相容別名：轉呼 build_campus_graph。"""
    return build_campus_graph(map_path)
