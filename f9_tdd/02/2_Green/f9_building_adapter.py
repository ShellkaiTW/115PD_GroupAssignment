"""
F9 教室 - 建築物映射模組
狀態：Green
"""


def build_room_to_building_map(classrooms_data: dict) -> dict[str, str]:
    """走訪 data["classrooms"] 雙層巢狀結構，建立 {教室名稱: 大樓名稱} 查詢字典。"""
    if not isinstance(classrooms_data, dict):
        return {}

    room_map: dict[str, str] = {}
    for raw_building, rooms in classrooms_data.items():
        if not isinstance(rooms, dict):
            continue
        building = raw_building.strip() if isinstance(raw_building, str) else ""
        if not building:
            continue

        for raw_room in rooms.keys():
            room = raw_room.strip() if isinstance(raw_room, str) else ""
            if not room:
                continue
            if room in room_map and room_map[room] != building:
                raise ValueError(f"教室名稱重複出現在多棟大樓：{room}")
            room_map[room] = building

    return room_map


def get_course_building(
    course_or_room: dict | str,
    room_map: dict[str, str],
) -> str | None:
    """由課程字典（讀取 class_room）或教室名稱字串查詢所屬大樓；查無回傳 None。"""
    if not isinstance(room_map, dict) or not room_map:
        return None

    if isinstance(course_or_room, dict):
        raw_room = course_or_room.get("class_room")
    elif isinstance(course_or_room, str):
        raw_room = course_or_room
    else:
        return None

    if not isinstance(raw_room, str):
        return None

    room = raw_room.strip()
    if not room:
        return None

    return room_map.get(room)
