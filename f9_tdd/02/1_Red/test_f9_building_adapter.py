"""
F9 教室 - 建築物映射模組單元測試
待測模組：f9_building_adapter.py
"""

import copy
import sys
from pathlib import Path

import pytest

CURRENT_DIR = Path(__file__).resolve().parent
PARENT_DIR = CURRENT_DIR.parent
if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))
if str(PARENT_DIR) not in sys.path:
    sys.path.append(str(PARENT_DIR))

from f9_building_adapter import build_room_to_building_map, get_course_building


def _sample_classrooms() -> dict:
    """模擬 data.json 既有之 classrooms 結構。"""
    return {
        "第一教學大樓": {
            "一教101": {"capacity": 60, "equipment": ["投影機"]},
            "一教205": {"capacity": 45, "equipment": ["白板"]},
        },
        "第六教學大樓": {
            "六教301": {"capacity": 50, "equipment": ["投影機", "麥克風"]},
        },
        "共同科館": {
            "共科411": {"capacity": 40, "equipment": ["投影機"]},
        },
    }


def _sample_room_map() -> dict[str, str]:
    """提供 get_course_building 獨立測試用之固定映射字典。"""
    return {
        "一教101": "第一教學大樓",
        "一教205": "第一教學大樓",
        "六教301": "第六教學大樓",
        "共科411": "共同科館",
    }


# =========================================================
# build_room_to_building_map 測試案例（11 項）
# =========================================================

def test_build_map_normal_nested_classrooms():
    """正常：多棟大樓各含多間教室，能正確攤平為 {教室: 大樓}。"""
    result = build_room_to_building_map(_sample_classrooms())

    assert result == _sample_room_map()


def test_build_map_does_not_mutate_input():
    """純函式：建立映射表不得修改傳入的 classrooms_data。"""
    data = _sample_classrooms()
    snapshot = copy.deepcopy(data)

    result = build_room_to_building_map(data)
    assert isinstance(result, dict)
    assert "一教101" in result
    assert data == snapshot


def test_build_map_empty_dict_returns_empty():
    """邊界：傳入空字典 {} 回傳 {}。"""
    assert build_room_to_building_map({}) == {}


def test_build_map_skips_building_with_no_rooms():
    """邊界：某大樓底下無教室（空字典）時略過，不影響其他大樓。"""
    data = {
        "圖書館": {},
        "第一教學大樓": {"一教101": {"capacity": 60}},
    }
    assert build_room_to_building_map(data) == {"一教101": "第一教學大樓"}


def test_build_map_strips_outer_whitespace():
    """邊界：大樓或教室鍵名前後含空白時應去除前後空白（保留中間空白）。"""
    data = {
        " 第一教學大樓 ": {
            " 一教 101 ": {"capacity": 60},
        },
    }
    assert build_room_to_building_map(data) == {"一教 101": "第一教學大樓"}


@pytest.mark.parametrize("bad_input", [None, [], "invalid", 123])
def test_build_map_non_dict_input_returns_empty(bad_input):
    """異常：頂層傳入非 dict 型別時回傳 {}，不拋出未預期例外。"""
    assert build_room_to_building_map(bad_input) == {}


def test_build_map_skips_malformed_building_value():
    """異常：單一大樓的值非 dict 時略過該筆，不影響其餘正常資料。"""
    data = {
        "壞資料館": ["一教101"],
        "第一教學大樓": {"一教101": {"capacity": 60}},
    }
    assert build_room_to_building_map(data) == {"一教101": "第一教學大樓"}


def test_build_map_duplicate_room_across_buildings_raises_value_error():
    """異常：同名教室出現在不同大樓造成映射歧義時拋出 ValueError。"""
    data = {
        "第一教學大樓": {"101": {"capacity": 60}},
        "第二教學大樓": {"101": {"capacity": 50}},
    }
    with pytest.raises(ValueError):
        build_room_to_building_map(data)


# =========================================================
# get_course_building 測試案例（18 項）
# =========================================================

def test_get_building_from_course_dict():
    """正常：傳入含 class_room 的課程字典，回傳對應大樓名稱。"""
    course = {"course_id": "CS101", "class_room": "一教101"}
    assert get_course_building(course, _sample_room_map()) == "第一教學大樓"


def test_get_building_from_room_string():
    """正常：直接傳入教室名稱字串，回傳對應大樓名稱。"""
    assert get_course_building("共科411", _sample_room_map()) == "共同科館"


def test_get_building_strips_whitespace():
    """邊界：教室字串或 class_room 前後含空白時仍能正確查詢。"""
    room_map = _sample_room_map()
    assert get_course_building("  一教101  ", room_map) == "第一教學大樓"
    assert get_course_building({"class_room": " 一教101 "}, room_map) == "第一教學大樓"


def test_get_building_does_not_mutate_inputs():
    """純函式：查詢時不得修改傳入的 course 字典與 room_map。"""
    room_map = _sample_room_map()
    course = {"course_id": "CS101", "class_room": "一教101"}
    course_before = copy.deepcopy(course)
    map_before = copy.deepcopy(room_map)

    assert get_course_building(course, room_map) == "第一教學大樓"
    assert course == course_before
    assert room_map == map_before


def test_get_building_with_empty_room_map_returns_none():
    """邊界：room_map 為空字典時統一回傳 None。"""
    assert get_course_building("一教101", {}) is None


@pytest.mark.parametrize(
    "query",
    [
        "不存在教室",
        "",
        "   ",
        {"course_id": "CS101"},                       # 缺 class_room 欄位
        {"course_id": "CS101", "class_room": ""},     # 空字串
        {"course_id": "CS101", "class_room": "   "},  # 純空白
        {"course_id": "CS101", "class_room": None},   # None 值
        {"course_id": "CS101", "class_room": 101},    # 非字串
        {"course_id": "CS101", "class_room": "未知999"},
        None,
        123,
        ["一教101"],
    ],
)
def test_get_building_missing_or_invalid_returns_none(query):
    """異常／查無資料：缺欄位、空值、未知教室或非法型別統一回傳 None。"""
    assert get_course_building(query, _sample_room_map()) is None


def test_get_building_non_dict_room_map_returns_none():
    """異常：room_map 非 dict（例如 None）時回傳 None。"""
    assert get_course_building("一教101", None) is None
