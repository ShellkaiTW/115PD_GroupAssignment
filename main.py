"""選課排課系統主程式。

整合既有 F1～F5 功能，以及目前專案中已實作的 F7、F8、F9 模組。
各核心演算法仍由其原始模組負責；本檔案主要處理 CLI 導覽、輸入及模組派發。
"""

from __future__ import annotations

import importlib.util
import os
import sys
from pathlib import Path
from typing import Callable


PROJECT_ROOT = Path(__file__).resolve().parent
DATA_FILE = PROJECT_ROOT / "data.json"


# ---------------------------------------------------------------------------
# 模組搜尋路徑
# ---------------------------------------------------------------------------
# 部分舊模組使用「from xxx import ...」的匯入方式，因此需要將模組目錄
# 加入 sys.path。F1_search 也使用了同名的 F1_search.py，故其 menu.py
# 會在執行時以檔案路徑載入，避免與資料夾套件名稱衝突。
MODULE_DIRECTORIES = (
    "f1_edit",
    "f2_courses_selection",
    "f3_timetable",
    "f4_edit",
    "f5",
    "f7",
    "f8",
    "F1_search",
)

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

for directory in MODULE_DIRECTORIES:
    directory_path = str(PROJECT_ROOT / directory)
    if directory_path not in sys.path:
        sys.path.insert(0, directory_path)


# ---------------------------------------------------------------------------
# 既有功能模組
# ---------------------------------------------------------------------------
from general_fun import clear_screen, load_json

from f1_add.menu import add_ui
from f1_edit.edit_menu import edit_menu
from f1_delete.f1_del_model import del_ui

from f2_courses_selection.menu import system_ui

from f3_timetable.timetable_menu import timetable_menu
from f3_timetable.f3_featureHandle import f3_handle

from f4_cancel.f4_cancel import del_ui as cancel_activity_ui
from f4_edit.edit_menu import edit_menu as edit_activity_menu

from f5.f5_menu import run_f5_menu


# F7：多條件最佳課表搜尋
from f7.f7_searcher import search_feasible_schedules
from f7.f7_scorer import score_and_rank_schedules

# F8：窮舉／回溯搜尋與一致性驗證
from f8.f8_dataset import SUPPORTED_SIZES, generate_f8_dataset
from f8.f8_exhaustive import exhaustive_search
from f8.f8_backtracking import backtracking_search
from f8.f8_unit_5.f8_verifier import verify_consistency

# F9：教室與建築物映射。此專案目前尚未包含 Graph/BFS/Dijkstra 模組。
from f9.f9_building_adapter import (
    build_room_to_building_map,
    get_course_building,
)


# ---------------------------------------------------------------------------
# 共用 CLI 工具
# ---------------------------------------------------------------------------
def _pause(message: str = "按 Enter 返回主選單...") -> None:
    try:
        input(f"\n{message}")
    except EOFError:
        pass


def _run_feature(feature_name: str, feature: Callable[[], object]) -> None:
    """執行一項功能，避免單一模組的例外直接關閉主程式。"""
    clear_screen()
    try:
        feature()
    except KeyboardInterrupt:
        print("\n已取消目前操作。")
    except Exception as exc:
        print(
            f"\n【功能執行錯誤】{feature_name}\n"
            f"{type(exc).__name__}: {exc}"
        )
    _pause()


def _load_project_data() -> dict:
    """載入專案根目錄的資料，並檢查最基本的資料結構。"""
    data = load_json(DATA_FILE)
    if not isinstance(data, dict):
        raise ValueError("data.json 最外層必須是 JSON 物件。")

    for key in ("students", "courses", "activities"):
        if key not in data or not isinstance(data[key], list):
            raise ValueError(f"data.json 缺少有效的 {key} 清單。")

    return data


def _split_input_tokens(raw_text: str) -> list[str]:
    """支援逗號、頓號、空白及全形逗號分隔輸入。"""
    normalized = raw_text.replace("，", ",").replace("、", ",")
    tokens = []
    for part in normalized.replace("\t", " ").replace("\n", " ").split(","):
        tokens.extend(token.strip() for token in part.split() if token.strip())
    return tokens


def _read_float(prompt: str, default: float) -> float:
    while True:
        raw_value = input(f"{prompt}（預設 {default:g}）：").strip()
        if raw_value == "":
            return float(default)
        try:
            value = float(raw_value)
            if value < 0:
                print("請輸入大於或等於 0 的數字。")
                continue
            return value
        except ValueError:
            print("格式錯誤，請輸入數字。")


def _read_course_ids(prompt: str, courses: list[dict]) -> list[str]:
    """讀取課程代號清單；按 Enter 表示不指定。"""
    course_map = {
        str(course.get("course_id", "")).strip().upper(): course
        for course in courses
        if course.get("course_id")
    }

    print(f"\n{prompt}")
    print("可用課程：")
    for course_id in sorted(course_map):
        course = course_map[course_id]
        print(f"  {course_id:<10} {course.get('course_name', '')}")

    while True:
        raw_value = input("請輸入課程代號（可用逗號分隔；直接 Enter 略過）：").strip()
        if not raw_value:
            return []

        selected_ids = []
        invalid_ids = []
        for course_id in _split_input_tokens(raw_value):
            normalized_id = course_id.upper()
            if normalized_id not in course_map:
                invalid_ids.append(course_id)
            elif normalized_id not in selected_ids:
                selected_ids.append(normalized_id)

        if invalid_ids:
            print(f"找不到以下課程代號：{', '.join(invalid_ids)}，請重新輸入。")
            continue
        return selected_ids


def _read_time_slots(prompt: str) -> list[str]:
    """讀取 F7 禁排時段，格式為星期 1–7 加節次 1–9/a/b/c。"""
    valid_periods = set("123456789abc")
    print(f"\n{prompt}")
    while True:
        raw_value = input("請輸入時段（例如 11、2a；逗號分隔；Enter 略過）：").strip()
        if not raw_value:
            return []

        slots = []
        invalid = []
        for value in _split_input_tokens(raw_value):
            slot = value.lower()
            if len(slot) != 2 or slot[0] not in "1234567" or slot[1] not in valid_periods:
                invalid.append(value)
            elif slot not in slots:
                slots.append(slot)

        if invalid:
            print(f"時段格式錯誤：{', '.join(invalid)}。例如星期一第 1 節請輸入 11。")
            continue
        return slots


def _read_preferred_days() -> list[str]:
    print("\n偏好上課星期（1–7，逗號分隔；Enter 略過）")
    while True:
        raw_value = input("請輸入偏好星期：").strip()
        if not raw_value:
            return []
        days = _split_input_tokens(raw_value)
        invalid = [day for day in days if len(day) != 1 or day not in "1234567"]
        if invalid:
            print(f"星期格式錯誤：{', '.join(invalid)}。請輸入 1 到 7。")
            continue
        return list(dict.fromkeys(days))


# ---------------------------------------------------------------------------
# F1：查詢
# ---------------------------------------------------------------------------
def run_search_menu() -> None:
    """載入既有 F1 查詢選單。

    F1_search/menu.py 使用同資料夾內的 search.json，故只在執行該選單時
    暫時切換工作目錄；返回後會恢復原本目錄，不影響其他模組的 data.json。
    """
    search_directory = PROJECT_ROOT / "F1_search"
    menu_path = search_directory / "menu.py"
    if not menu_path.is_file():
        raise FileNotFoundError(f"找不到查詢選單：{menu_path}")

    module_name = "_project_f1_search_menu"
    spec = importlib.util.spec_from_file_location(module_name, menu_path)
    if spec is None or spec.loader is None:
        raise ImportError("無法載入 F1 查詢選單。")

    module = importlib.util.module_from_spec(spec)
    previous_directory = Path.cwd()
    try:
        os.chdir(search_directory)
        spec.loader.exec_module(module)
        module.search_menu()
    finally:
        os.chdir(previous_directory)


# ---------------------------------------------------------------------------
# F7：多條件最佳課表搜尋
# ---------------------------------------------------------------------------
def run_f7_menu() -> None:
    """依照輸入的必修、學分、禁排與偏好條件搜尋並排序可行課表。"""
    data = _load_project_data()
    courses = data.get("courses", [])
    students = data.get("students", [])

    if not courses:
        print("目前沒有課程資料，無法進行最佳課表搜尋。")
        return

    print("\n========== F7 多條件最佳課表搜尋 ==========")
    student_id = input("學生學號（直接 Enter 使用自訂學分範圍）：").strip()

    default_min_credits = 0.0
    default_max_credits = 25.0
    if student_id:
        student = next(
            (item for item in students if str(item.get("student_id")) == student_id),
            None,
        )
        if student is None:
            print(f"找不到學生 {student_id}，改以自訂學分範圍進行搜尋。")
        else:
            try:
                default_min_credits = float(student.get("credits_min") or 0)
                default_max_credits = float(student.get("credits_max") or 25)
            except (TypeError, ValueError):
                default_min_credits, default_max_credits = 0.0, 25.0
            print(
                f"已載入學生：{student.get('name', student.get('student_name', ''))} "
                f"({student_id})；學分範圍預設為 "
                f"{default_min_credits:g}–{default_max_credits:g}。"
            )

    credits_min = _read_float("最低學分", default_min_credits)
    credits_max = _read_float("最高學分", default_max_credits)
    while credits_min > credits_max:
        print("最低學分不可大於最高學分，請重新輸入。")
        credits_min = _read_float("最低學分", default_min_credits)
        credits_max = _read_float("最高學分", default_max_credits)

    required_ids = _read_course_ids("設定本次課表必須納入的課程", courses)
    preferred_ids = _read_course_ids("設定希望優先修習的課程", courses)
    unavailable_times = _read_time_slots("設定不可上課時段")
    preferred_days = _read_preferred_days()

    course_map = {
        str(course.get("course_id", "")).strip().upper(): course
        for course in courses
        if course.get("course_id")
    }
    required_courses = [course_map[course_id] for course_id in required_ids]
    required_set = set(required_ids)
    elective_courses = [
        course
        for course in courses
        if str(course.get("course_id", "")).strip().upper() not in required_set
    ]

    print("\n正在搜尋可行課表，請稍候……")
    schedules = search_feasible_schedules(
        required_courses=required_courses,
        elective_courses=elective_courses,
        credits_min=credits_min,
        credits_max=credits_max,
        unavailable_times=unavailable_times,
    )

    ranked_schedules = score_and_rank_schedules(
        schedules,
        preferred_ids=preferred_ids,
        preferred_days=preferred_days,
    )

    if not ranked_schedules:
        print("\n找不到符合所有必要條件的課表。")
        print("可嘗試放寬學分範圍、減少必修課或調整不可上課時段。")
        return

    print(f"\n共找到 {len(ranked_schedules)} 組可行課表，以下列出評分最高的前 10 組：")
    for rank, result in enumerate(ranked_schedules[:10], start=1):
        metrics = result["metrics"]
        print("\n" + "-" * 68)
        print(
            f"第 {rank} 名｜評分：{result['score']:.2f}｜"
            f"總學分：{metrics['total_credits']:g}｜"
            f"到校天數：{metrics['school_days']}｜"
            f"空堂數：{metrics['total_gaps']}｜"
            f"早八數：{metrics['early_classes']}"
        )
        for course in result["schedule"]:
            print(
                f"  {course.get('course_id', ''):<10} "
                f"{course.get('course_name', course.get('name', '')):<18} "
                f"{float(course.get('credits', 0)):g} 學分｜"
                f"時段：{', '.join(course.get('class_time', []))}"
            )
    print("\n" + "-" * 68)


# ---------------------------------------------------------------------------
# F8：搜尋演算法比較
# ---------------------------------------------------------------------------
def _run_f8_case(num_candidates: int, timeout_seconds: float) -> None:
    candidate_courses, constraints = generate_f8_dataset(num_candidates)

    print("\n" + "=" * 66)
    print(f"F8 測試資料：{num_candidates} 門候選課程｜單一演算法時間上限：{timeout_seconds:g} 秒")

    exhaustive_result = exhaustive_search(
        candidate_courses,
        constraints,
        timeout_seconds=timeout_seconds,
    )
    backtracking_result = backtracking_search(
        candidate_courses,
        constraints,
        timeout_seconds=timeout_seconds,
    )
    verification = verify_consistency(exhaustive_result, backtracking_result)

    for title, result in (
        ("窮舉搜尋", exhaustive_result),
        ("回溯搜尋", backtracking_result),
    ):
        timeout_label = "（達時間上限，結果未完整）" if result["timed_out"] else ""
        print(f"\n【{title}】{timeout_label}")
        print(f"  搜尋節點數：{result['nodes_visited']}")
        print(f"  執行時間：{result['elapsed_time']:.6f} 秒")
        print(f"  可行解數量：{result['feasible_count']}")

    status_labels = {
        "matched": "一致（兩種方法皆完成，結果集合相同）",
        "mismatch": "不一致（兩種方法產生的可行解集合不同）",
        "partial_due_to_timeout": "部分完成（至少一種方法達時間上限，不能視為完整比較）",
    }
    print("\n【一致性驗證】")
    print(f"  狀態：{status_labels.get(verification['status'], verification['status'])}")
    print(f"  驗證結果：{'通過' if verification['is_consistent'] else '未通過'}")

    if verification["only_in_exhaustive"]:
        print(f"  僅出現在窮舉搜尋：{len(verification['only_in_exhaustive'])} 組")
    if verification["only_in_backtracking"]:
        print(f"  僅出現在回溯搜尋：{len(verification['only_in_backtracking'])} 組")


def run_f8_menu() -> None:
    """執行 F8 指定規模或全部三組資料集的效能比較。"""
    print("\n========== F8 搜尋演算法比較 ==========")
    print("[1] 8 門候選課程")
    print("[2] 12 門候選課程")
    print("[3] 16 門候選課程")
    print("[4] 依序執行全部資料集（8、12、16 門）")
    print("[0] 返回主選單")

    choice = input("請選擇測試資料集：").strip()
    if choice == "0":
        return

    size_map = {"1": 8, "2": 12, "3": 16}
    if choice not in size_map and choice != "4":
        print("無效選項。")
        return

    while True:
        raw_timeout = input("每種演算法的時間上限（秒，預設 10）：").strip()
        if not raw_timeout:
            timeout_seconds = 10.0
            break
        try:
            timeout_seconds = float(raw_timeout)
            if timeout_seconds <= 0:
                print("時間上限必須大於 0。")
                continue
            break
        except ValueError:
            print("請輸入有效數字。")

    selected_sizes = list(SUPPORTED_SIZES) if choice == "4" else [size_map[choice]]
    for num_candidates in selected_sizes:
        _run_f8_case(num_candidates, timeout_seconds)


# ---------------------------------------------------------------------------
# F9：教室與建築物映射查詢
# ---------------------------------------------------------------------------
def run_f9_menu() -> None:
    """提供目前已完成的教室－建築物映射查詢。"""
    data = _load_project_data()
    room_map = build_room_to_building_map(data.get("classrooms", {}))

    if not room_map:
        print("目前沒有可用的教室／建築物資料。")
        return

    rooms_by_building: dict[str, list[str]] = {}
    for room_name, building_name in room_map.items():
        rooms_by_building.setdefault(building_name, []).append(room_name)

    while True:
        print("\n========== F9 教室與建築物資料 ==========")
        print("[1] 查詢教室所屬建築物")
        print("[2] 列出某棟建築物的教室")
        print("[3] 查看課程教室與建築物對照")
        print("[0] 返回主選單")
        print("提示：目前已接入教室－建築物映射；校園 Graph、BFS／Dijkstra 路徑搜尋尚未包含在此版本。")

        choice = input("請選擇功能：").strip()
        if choice == "0":
            return

        if choice == "1":
            room_name = input("請輸入教室名稱：").strip()
            building_name = get_course_building(room_name, room_map)
            if building_name:
                print(f"教室 {room_name} 位於：{building_name}")
            else:
                print(f"查無教室：{room_name}")

        elif choice == "2":
            building_names = sorted(rooms_by_building)
            print("\n現有建築物：" + "、".join(building_names))
            building_name = input("請輸入建築物名稱：").strip()
            room_names = rooms_by_building.get(building_name)
            if room_names:
                print(f"\n{building_name}（{len(room_names)} 間教室）：")
                for room_name in sorted(room_names):
                    print(f"  - {room_name}")
            else:
                print(f"查無建築物：{building_name}")

        elif choice == "3":
            print("\n課程教室與建築物對照：")
            for course in data.get("courses", []):
                room_name = str(course.get("class_room", "")).strip()
                building_name = get_course_building(course, room_map)
                print(
                    f"  {course.get('course_id', ''):<10} "
                    f"{course.get('course_name', ''):<18} "
                    f"教室：{room_name or '未設定'}｜"
                    f"建築物：{building_name or '查無資料'}"
                )

        else:
            print("無效選項，請重新輸入。")


# ---------------------------------------------------------------------------
# 主選單
# ---------------------------------------------------------------------------
def print_main_menu() -> None:
    print("\n============================================")
    print("    國立臺北科技大學 選課排課系統")
    print("============================================")
    print("[1]  查詢模組 (Search)")
    print("[2]  新增學生／課程資料 (Add)")
    print("[3]  編輯學生／課程資料 (Edit)")
    print("[4]  刪除學生／課程資料 (Delete)")
    print("[5]  加選課程 (Course Selection)")
    print("[6]  個人課表 (Timetable)")
    print("[7]  空堂與時段查詢 (Free Slot)")
    print("[8]  活動資料取消 (Cancel Activity)")
    print("[9]  多條件課程篩選 (F5 Course Filter)")
    print("[10] 活動編輯與合適教室篩選 (F4 Activity Edit)")
    print("[11] 多條件最佳課表搜尋 (F7 Best Schedule)")
    print("[12] 窮舉／回溯搜尋比較 (F8 Algorithm Comparison)")
    print("[13] 教室與建築物映射查詢 (F9 Building Adapter)")
    print("[0]  結束系統")
    print("============================================")


def main() -> None:
    """主程式入口。所有相對路徑均以專案根目錄為基準。"""
    previous_directory = Path.cwd()
    os.chdir(PROJECT_ROOT)

    handlers: dict[str, tuple[str, Callable[[], object]]] = {
        "1": ("查詢模組", run_search_menu),
        "2": ("新增資料", add_ui),
        "3": ("編輯資料", edit_menu),
        "4": ("刪除資料", del_ui),
        "5": ("加選課程", system_ui),
        "6": ("個人課表", timetable_menu),
        "7": ("空堂與時段查詢", f3_handle),
        "8": ("活動資料取消", cancel_activity_ui),
        "9": ("多條件課程篩選", run_f5_menu),
        "10": ("活動編輯與合適教室篩選", edit_activity_menu),
        "11": ("多條件最佳課表搜尋 F7", run_f7_menu),
        "12": ("搜尋演算法比較 F8", run_f8_menu),
        "13": ("教室與建築物映射 F9", run_f9_menu),
    }

    try:
        while True:
            clear_screen()
            print_main_menu()
            choice = input("請選擇功能代號 (0-13)：").strip()

            if choice == "0":
                clear_screen()
                print("系統已安全關閉，感謝使用！")
                break

            selected_handler = handlers.get(choice)
            if selected_handler is None:
                print("無效代號，請重新選擇。")
                _pause()
                continue

            feature_name, feature = selected_handler
            _run_feature(feature_name, feature)

    except (EOFError, KeyboardInterrupt):
        print("\n收到結束訊號，系統已關閉。")
    finally:
        os.chdir(previous_directory)


if __name__ == "__main__":
    main()
