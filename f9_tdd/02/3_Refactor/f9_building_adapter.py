"""
F9 教室 - 建築物映射模組
狀態：Refactor
"""

from typing import Any


def _normalize_label(value: Any) -> str:
    """將輸入正規化為去除前後空白的字串；非字串回傳空字串。"""
    if not isinstance(value, str):
        return ""
    return value.strip()


def _extract_room_name(course_or_room: Any) -> str:
    """從課程字典（class_room 欄位）或教室名稱字串取出正規化教室名稱。"""
    if isinstance(course_or_room, dict):
        return _normalize_label(course_or_room.get("class_room"))
    return _normalize_label(course_or_room)


def build_room_to_building_map(classrooms_data: dict) -> dict[str, str]:
    """走訪 data["classrooms"] 雙層巢狀結構，建立 {教室名稱: 大樓名稱} 查詢字典。

    Args:
        classrooms_data: 雙層字典，格式為 {大樓名稱: {教室名稱: 教室屬性}}。

    Returns:
        反查字典 {教室名稱: 大樓名稱}；若頂層非 dict 則回傳 {}。

    Raises:
        ValueError: 當相同教室名稱同時出現在多棟不同大樓時拋出。
    """
    if not isinstance(classrooms_data, dict):
        return {}

    room_map: dict[str, str] = {}
    for raw_building, rooms in classrooms_data.items():
        building = _normalize_label(raw_building)
        if not building or not isinstance(rooms, dict):
            continue

        for raw_room in rooms:
            room = _normalize_label(raw_room)
            if not room:
                continue

            existing_building = room_map.get(room)
            if existing_building is not None and existing_building != building:
                raise ValueError(
                    f"教室名稱重複出現在多棟大樓：{room}（{existing_building} 與 {building}）"
                )
            room_map[room] = building

    return room_map


def get_course_building(
    course_or_room: dict | str,
    room_map: dict[str, str],
) -> str | None:
    """由課程字典（讀取 class_room）或教室名稱字串查詢所屬大樓。

    Args:
        course_or_room: 課程字典（需含 class_room 鍵）或教室名稱字串。
        room_map: 由 build_room_to_building_map 建立的 {教室名稱: 大樓名稱} 字典。

    Returns:
        對應的大樓名稱；若查無資料或輸入不合法則回傳 None。
    """
    if not isinstance(room_map, dict) or not room_map:
        return None

    room = _extract_room_name(course_or_room)
    if not room:
        return None

    return room_map.get(room)
