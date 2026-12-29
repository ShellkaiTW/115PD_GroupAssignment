"""
F9 教室 - 建築物映射模組
狀態：Red
"""


def build_room_to_building_map(classrooms_data: dict) -> dict[str, str]:
    """走訪 data["classrooms"] 雙層巢狀結構，建立查詢字典。"""
    raise NotImplementedError("TDD Red: 尚未實作 build_room_to_building_map")


def get_course_building(
    course_or_room: dict | str,
    room_map: dict[str, str],
) -> str | None:
    """由課程字典（讀取 class_room）或教室名稱字串查詢所屬大樓；查無回傳 None。"""
    raise NotImplementedError("TDD Red: 尚未實作 get_course_building")
