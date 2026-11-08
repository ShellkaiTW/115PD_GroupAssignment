import json
import sys
from pathlib import Path

import pytest

# 專案根目錄：F3測試 的上一層
PROJECT_ROOT = Path(__file__).resolve().parent.parent
F3_MODULE_DIR = PROJECT_ROOT / "f3_timetable"
TEST_DATA_FILE = Path(__file__).resolve().parent / "testDate.json"

# 讓 pytest 能匯入組員的 F3 模組；不修改組員原始程式
if str(F3_MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(F3_MODULE_DIR))

@pytest.fixture
def f3_data():
    """每個測試都重新讀取測試 JSON，避免測試間互相污染。"""
    with TEST_DATA_FILE.open("r", encoding="utf-8") as file:
        return json.load(file)

@pytest.fixture
def student_with_courses(f3_data):
    return f3_data["students"][0]

@pytest.fixture
def empty_student(f3_data):
    return f3_data["students"][1]

@pytest.fixture
def all_slots():
    """星期一至星期日，每天第 1–9、a、b、c 節，共 84 格。"""
    return tuple(
        f"{day}{period}"
        for day in "1234567"
        for period in ("1", "2", "3", "4", "5", "6", "7", "8", "9", "a", "b", "c")
    )
