import sys
from pathlib import Path

CURRENT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = CURRENT_DIR.parent
if str(CURRENT_DIR) not in sys.path:
    sys.path.append(str(CURRENT_DIR))
if str(PROJECT_ROOT) not in sys.path:
    sys.path.append(str(PROJECT_ROOT))

import edit_activity
from general_fun import class_time_input, load_json, save_json

DATA_FILE = PROJECT_ROOT / "data.json"


def _filter_classroom_ui(full_data: dict):
    print("\n=== 篩選合適教室 ===")
    capacity = edit_activity._positive_int_input(
        "請輸入預計人數上限（必填）：\n", min_value=1, allow_null_string=False
    )
    if capacity is None:
        return

    class_time = class_time_input("請輸入活動時段（必填，例如 45）：\n", allow_null_string=False)
    if not class_time:
        return

    date_from = edit_activity._date_input("請輸入開始日期 (YYYYMMDD，可留空)：\n")
    date_due = edit_activity._date_input("請輸入結束日期 (YYYYMMDD，可留空)：\n")
    equip_raw = input("請輸入場地設備需求（多項請以逗號分隔，可留空）：\n").strip()
    required_equipment = [e.strip() for e in equip_raw.split(",") if e.strip()] if equip_raw else []

    suitable_rooms, unmet_conditions = edit_activity.filter_suitable_classrooms(
        full_data,
        required_capacity=capacity,
        class_time=class_time,
        required_equipment=required_equipment,
        date_from=date_from if date_from != "" else None,
        date_due=date_due if date_due != "" else None,
    )

    if suitable_rooms:
        print(f"\n共找到 {len(suitable_rooms)} 間合適教室：")
        for room in suitable_rooms:
            print(
                f"  - {room['class_room']}（{room['building']}，容量 {room['capacity']} 人，"
                f"設備：{', '.join(room['equipment'])}）"
            )
        print()
    else:
        print("\n【查詢結果】無合適教室，未滿足的條件如下：")
        for reason in unmet_conditions:
            print(f"  - {reason}")
        print()


def edit_menu():
    while True:
        print("請選擇需要執行的活動管理代號：\n")
        print("[1] 編輯活動資料 (Edit Activity)")
        print("[2] 篩選合適教室 (Filter Suitable Classrooms)")
        print("[0] 返回主選單 (Cancel)")

        choice = input().strip()

        if choice == "1":
            full_data = load_json(DATA_FILE)

            is_canceled = edit_activity.edit_activity_process(full_data)
            if is_canceled == "0":
                continue

            save_json(DATA_FILE, full_data)

        elif choice == "2":
            full_data = load_json(DATA_FILE)
            _filter_classroom_ui(full_data)

        elif choice == "0":
            print("正在返回主選單...\n")
            break


if __name__ == "__main__":
    edit_menu()