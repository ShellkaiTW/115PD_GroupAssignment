import sys
from datetime import datetime
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.append(str(PROJECT_ROOT))

from general_fun import class_time_input, find_time_overlap, format_time_codes

VALID_DAYS = "1234567"
VALID_PERIODS = "123456789abc"


def is_activity_id_in_data(activity_id: str, activity_data: dict) -> bool:
    return any(
        record.get("activity_id") == activity_id
        for record in activity_data.get("activities", [])
    )


def get_activity_by_id(activity_id: str, activity_data: dict):
    for record in activity_data.get("activities", []):
        if record.get("activity_id") == activity_id:
            return record
    return None


def flatten_classrooms(activity_data: dict) -> dict:
    classrooms = activity_data.get("classrooms", {})
    flat = {}
    for key, value in classrooms.items():
        if isinstance(value, dict) and "capacity" in value:
            flat[key] = {
                "building": value.get("building", ""),
                "capacity": value.get("capacity", 0),
                "equipment": list(value.get("equipment", [])),
            }
        elif isinstance(value, dict):
            for room_name, room_info in value.items():
                if isinstance(room_info, dict):
                    flat[room_name] = {
                        "building": key,
                        "capacity": room_info.get("capacity", 0),
                        "equipment": list(room_info.get("equipment", [])),
                    }
    return flat


def is_valid_date_code(date_value) -> bool:
    if isinstance(date_value, bool):
        return False
    date_str = str(date_value)
    if len(date_str) != 8 or not date_str.isdigit():
        return False
    try:
        datetime.strptime(date_str, "%Y%m%d")
        return True
    except ValueError:
        return False


def is_valid_time_code(time_code: str) -> bool:
    if not isinstance(time_code, str) or len(time_code) != 2:
        return False
    code = time_code.lower()
    return code[0] in VALID_DAYS and code[1] in VALID_PERIODS


def dates_overlap(date_from_a, date_due_a, date_from_b, date_due_b) -> bool:
    if None in (date_from_a, date_due_a, date_from_b, date_due_b):
        return True
    return int(date_from_a) <= int(date_due_b) and int(date_from_b) <= int(date_due_a)


def check_classroom_time_conflict(
    classroom: str,
    class_time: list,
    activity_data: dict,
    exclude_activity_id: str = None,
    date_from: int = None,
    date_due: int = None,
) -> list:
    target_times = [class_time] if isinstance(class_time, str) else list(class_time)
    conflicts = []

    for course in activity_data.get("courses", []):
        if course.get("class_room") == classroom:
            overlap = find_time_overlap(target_times, course.get("class_time", []))
            if overlap:
                conflicts.append(
                    {
                        "type": "課程",
                        "id": course.get("course_id", ""),
                        "name": course.get("course_name", ""),
                        "overlap": overlap,
                    }
                )

    for activity in activity_data.get("activities", []):
        if exclude_activity_id and activity.get("activity_id") == exclude_activity_id:
            continue
        if activity.get("class_room") == classroom:
            if not dates_overlap(
                date_from,
                date_due,
                activity.get("date_from"),
                activity.get("date_due"),
            ):
                continue
            overlap = find_time_overlap(target_times, activity.get("class_time", []))
            if overlap:
                conflicts.append(
                    {
                        "type": "活動",
                        "id": activity.get("activity_id", ""),
                        "name": activity.get("activity_name", ""),
                        "overlap": overlap,
                    }
                )

    return conflicts


def filter_suitable_classrooms(
    activity_data: dict,
    required_capacity: int,
    class_time: list,
    required_equipment: list = None,
    exclude_activity_id: str = None,
    date_from: int = None,
    date_due: int = None,
) -> tuple:
    flat_rooms = flatten_classrooms(activity_data)
    req_equip = [e.strip() for e in (required_equipment or []) if e.strip()]

    if not flat_rooms:
        return [], ["系統中尚無可用教室資料"]

    capacity_passed = {}
    equipment_passed = {}
    suitable = []

    for room_name, info in flat_rooms.items():
        if info["capacity"] >= required_capacity:
            capacity_passed[room_name] = info
        if all(eq in info["equipment"] for eq in req_equip):
            equipment_passed[room_name] = info

    both_passed = {
        room_name: info
        for room_name, info in capacity_passed.items()
        if room_name in equipment_passed
    }

    for room_name, info in both_passed.items():
        conflicts = check_classroom_time_conflict(
            room_name,
            class_time,
            activity_data,
            exclude_activity_id=exclude_activity_id,
            date_from=date_from,
            date_due=date_due,
        )
        if not conflicts:
            suitable.append(
                {
                    "class_room": room_name,
                    "building": info["building"],
                    "capacity": info["capacity"],
                    "equipment": info["equipment"],
                }
            )

    suitable.sort(key=lambda item: (item["capacity"], item["class_room"]))

    unmet_conditions = []
    if not suitable:
        if not capacity_passed:
            max_cap = max((info["capacity"] for info in flat_rooms.values()), default=0)
            unmet_conditions.append(
                f"教室容量不足：需求 {required_capacity} 人，目前系統最大教室容量僅 {max_cap} 人"
            )
        if req_equip and not equipment_passed:
            unmet_conditions.append(
                f"設備需求未滿足：無教室同時具備 {', '.join(req_equip)}"
            )
        if capacity_passed and equipment_passed and not both_passed:
            unmet_conditions.append(
                f"容量與設備條件無法同時滿足：無教室同時達到 {required_capacity} 人容量並具備 {', '.join(req_equip)}"
            )
        if both_passed:
            unmet_conditions.append(
                f"可用時段衝突：符合容量與設備條件的 {len(both_passed)} 間教室在 {format_time_codes(class_time)} 皆已被課程或活動占用"
            )

    return suitable, unmet_conditions


def validate_activity_update(
    edited_activity_data: dict,
    target_activity_id: str,
    activity_data: dict,
    required_equipment: list = None,
) -> tuple:
    errors = []
    existing = get_activity_by_id(target_activity_id, activity_data)
    if existing is None:
        return False, [f"活動 {target_activity_id} 不存在於現有資料庫中"]

    valid_updates = {
        key: value
        for key, value in edited_activity_data.items()
        if value != "" and value is not None
    }

    new_id = valid_updates.get("activity_id", target_activity_id)
    if new_id != target_activity_id and is_activity_id_in_data(new_id, activity_data):
        errors.append(f"活動代號 {new_id} 已存在，不得重複")

    member_limit = valid_updates.get("member_limit", existing.get("member_limit"))
    member_limit_valid = True
    if isinstance(member_limit, bool) or not isinstance(member_limit, int) or member_limit < 1:
        errors.append("預計人數上限必須為大於或等於 1 的正整數")
        member_limit_valid = False

    enrolled = valid_updates.get("enrolled", existing.get("enrolled", 0))
    enrolled_valid = True
    if isinstance(enrolled, bool) or not isinstance(enrolled, int) or enrolled < 0:
        errors.append("已報名人數必須為大於或等於 0 的整數")
        enrolled_valid = False

    if member_limit_valid and enrolled_valid and enrolled > member_limit:
        errors.append(f"活動報名人數 ({enrolled}) 不得超過活動人數上限 ({member_limit})")

    date_from = valid_updates.get("date_from", existing.get("date_from"))
    date_due = valid_updates.get("date_due", existing.get("date_due"))
    date_from_valid = is_valid_date_code(date_from)
    date_due_valid = is_valid_date_code(date_due)
    if not date_from_valid:
        errors.append(f"開始日期格式錯誤：{date_from}（須為有效 YYYYMMDD 日期）")
    if not date_due_valid:
        errors.append(f"結束日期格式錯誤：{date_due}（須為有效 YYYYMMDD 日期）")
    if date_from_valid and date_due_valid and int(date_from) > int(date_due):
        errors.append(f"開始日期 ({date_from}) 不得晚於結束日期 ({date_due})")

    class_time = valid_updates.get("class_time", existing.get("class_time", []))
    time_valid = True
    if not isinstance(class_time, list) or len(class_time) == 0:
        errors.append("活動時段不可為空")
        time_valid = False
    else:
        invalid_codes = [t for t in class_time if not is_valid_time_code(t)]
        if invalid_codes:
            errors.append(f"活動時段格式錯誤：{', '.join(map(str, invalid_codes))}")
            time_valid = False

    class_room = valid_updates.get("class_room", existing.get("class_room", ""))
    if not class_room:
        errors.append("教室不可為空")
    else:
        flat_rooms = flatten_classrooms(activity_data)
        if flat_rooms:
            if class_room not in flat_rooms:
                errors.append(f"教室 {class_room} 不存在於教室資料庫中")
            else:
                room_info = flat_rooms[class_room]
                capacity = room_info["capacity"]
                if member_limit_valid and member_limit > capacity:
                    errors.append(
                        f"活動預計人數上限 ({member_limit}) 超過教室 {class_room} 容量 ({capacity})"
                    )
                if enrolled_valid and enrolled > capacity:
                    errors.append(
                        f"活動報名人數 ({enrolled}) 超過教室 {class_room} 容量 ({capacity})"
                    )
                req_equip = [e.strip() for e in (required_equipment or []) if e.strip()]
                missing_equip = [eq for eq in req_equip if eq not in room_info["equipment"]]
                if missing_equip:
                    errors.append(
                        f"教室 {class_room} 缺少所需設備：{', '.join(missing_equip)}"
                    )

        if time_valid:
            eff_from = int(date_from) if date_from_valid else None
            eff_due = int(date_due) if date_due_valid else None
            conflicts = check_classroom_time_conflict(
                class_room,
                class_time,
                activity_data,
                exclude_activity_id=target_activity_id,
                date_from=eff_from,
                date_due=eff_due,
            )
            for c in conflicts:
                errors.append(
                    f"教室 {class_room} 與{c['type']} {c['id']} {c['name']} 在 {format_time_codes(c['overlap'])} 衝堂"
                )

    return len(errors) == 0, errors


def update_activity_record(
    edited_activity_data: dict,
    target_activity_id: str,
    activity_data: dict,
    required_equipment: list = None,
) -> tuple:
    is_valid, errors = validate_activity_update(
        edited_activity_data,
        target_activity_id,
        activity_data,
        required_equipment=required_equipment,
    )
    if not is_valid:
        return False, errors

    valid_updates = {
        key: value
        for key, value in edited_activity_data.items()
        if value != "" and value is not None
    }
    if "date_from" in valid_updates:
        valid_updates["date_from"] = int(valid_updates["date_from"])
    if "date_due" in valid_updates:
        valid_updates["date_due"] = int(valid_updates["date_due"])

    new_activity_id = valid_updates.get("activity_id")

    for activity_record in activity_data.get("activities", []):
        if activity_record.get("activity_id") == target_activity_id:
            activity_record.update(valid_updates)
            break

    if new_activity_id and new_activity_id != target_activity_id:
        for student in activity_data.get("students", []):
            act_ids = student.get("activity_id", [])
            if target_activity_id in act_ids:
                student["activity_id"] = [
                    new_activity_id if aid == target_activity_id else aid
                    for aid in act_ids
                ]

    return True, []


def _positive_int_input(placeholder: str, min_value: int = 1, allow_null_string: bool = True):
    while True:
        raw = input(placeholder).strip()
        if raw == "":
            if allow_null_string:
                return ""
            print("【錯誤】此欄位不可為空，請重新輸入！")
            continue
        if raw.lower() == "q":
            return "" if allow_null_string else None
        try:
            val = int(raw)
            if val < min_value:
                print(f"【錯誤】數值不得小於 {min_value}！")
                continue
            return val
        except ValueError:
            print("【格式錯誤】請輸入整數！")


def _date_input(placeholder: str, allow_null_string: bool = True):
    while True:
        raw = input(placeholder).strip()
        if raw == "":
            if allow_null_string:
                return ""
            print("【錯誤】日期不可為空，請重新輸入！")
            continue
        if raw.lower() == "q":
            return "" if allow_null_string else None
        if not is_valid_date_code(raw):
            print("【格式錯誤】請輸入 8 碼有效日期（例如 20261120）。")
            continue
        return int(raw)


def get_edited_activity_data(activity_data: dict):
    print("請依照指示輸入活動資料，留空為不修改\n")
    target_activity_id = input("請輸入欲修改的活動代號（必填），輸入 0 取消：\n").strip()

    if target_activity_id == "0":
        return "0", "0", []

    while target_activity_id == "":
        target_activity_id = input("活動代號不可為空，請重新輸入（輸入 0 取消）：\n").strip()
        if target_activity_id == "0":
            return "0", "0", []

    while not is_activity_id_in_data(target_activity_id, activity_data):
        target_activity_id = input("此活動不存在於現有資料庫，請重新輸入（輸入 0 取消）：\n").strip()
        if target_activity_id == "0":
            return "0", "0", []

    current = get_activity_by_id(target_activity_id, activity_data)
    print(
        f"\n目前活動資料：{current['activity_id']} | {current['activity_name']} | "
        f"主辦：{current.get('organizer', '')} | 日期：{current.get('date_from')}~{current.get('date_due')} | "
        f"時段：{format_time_codes(current.get('class_time', []))} | "
        f"教室：{current.get('class_room', '')} | "
        f"人數：{current.get('enrolled', 0)}/{current.get('member_limit', 0)}\n"
    )

    new_activity_id = input("請輸入該活動之新活動代號：\n").strip()
    if new_activity_id == target_activity_id:
        new_activity_id = ""
    elif new_activity_id != "" and is_activity_id_in_data(new_activity_id, activity_data):
        print(f"【錯誤】此活動代號 {new_activity_id} 已存在，請先修改後重試\n")
        return get_edited_activity_data(activity_data)

    new_activity_name = input("請輸入新活動名稱：\n").strip()
    new_organizer = input("請輸入新主辦單位／活動類型：\n").strip()

    new_date_from = _date_input("請輸入新開始日期 (YYYYMMDD)：\n")
    new_date_due = _date_input("請輸入新結束日期 (YYYYMMDD)：\n")

    eff_date_from = new_date_from if new_date_from != "" else current.get("date_from")
    eff_date_due = new_date_due if new_date_due != "" else current.get("date_due")
    while eff_date_from is not None and eff_date_due is not None and int(eff_date_from) > int(eff_date_due):
        print("【錯誤】開始日期不得晚於結束日期，請重新輸入！")
        new_date_from = _date_input("請輸入新開始日期 (YYYYMMDD)：\n")
        new_date_due = _date_input("請輸入新結束日期 (YYYYMMDD)：\n")
        eff_date_from = new_date_from if new_date_from != "" else current.get("date_from")
        eff_date_due = new_date_due if new_date_due != "" else current.get("date_due")

    new_member_limit = _positive_int_input("請輸入新預計人數上限：\n", min_value=1)
    new_enrolled = _positive_int_input("請輸入新已報名人數：\n", min_value=0)

    eff_member_limit = new_member_limit if new_member_limit != "" else current.get("member_limit", 1)
    eff_enrolled = new_enrolled if new_enrolled != "" else current.get("enrolled", 0)
    while eff_enrolled > eff_member_limit:
        print(f"【錯誤】已報名人數 ({eff_enrolled}) 不得超過活動人數上限 ({eff_member_limit})，請重新輸入！")
        new_member_limit = _positive_int_input("請輸入新預計人數上限：\n", min_value=1)
        new_enrolled = _positive_int_input("請輸入新已報名人數：\n", min_value=0)
        eff_member_limit = new_member_limit if new_member_limit != "" else current.get("member_limit", 1)
        eff_enrolled = new_enrolled if new_enrolled != "" else current.get("enrolled", 0)

    new_class_time = class_time_input("請輸入新活動時段（例如 45，留空不修改）：\n")
    eff_class_time = new_class_time if new_class_time != "" else current.get("class_time", [])

    equip_raw = input("請輸入場地設備需求（多項請以逗號分隔，留空不篩選）：\n").strip()
    required_equipment = [e.strip() for e in equip_raw.split(",") if e.strip()] if equip_raw else []

    suitable_rooms, unmet_conditions = filter_suitable_classrooms(
        activity_data,
        required_capacity=eff_member_limit,
        class_time=eff_class_time,
        required_equipment=required_equipment,
        exclude_activity_id=target_activity_id,
        date_from=eff_date_from,
        date_due=eff_date_due,
    )

    if suitable_rooms:
        print(f"\n符合條件的合適教室（共 {len(suitable_rooms)} 間，顯示前 10 間）：")
        for room in suitable_rooms[:10]:
            print(
                f"  - {room['class_room']}（{room['building']}，容量 {room['capacity']} 人，"
                f"設備：{', '.join(room['equipment'])}）"
            )
        print()
    else:
        print("\n【警告】目前無合適教室，未滿足的條件如下：")
        for reason in unmet_conditions:
            print(f"  - {reason}")
        print()

    new_classroom = input("請輸入新教室名稱（留空為不修改，輸入 0 取消本次編輯）：\n").strip()
    if new_classroom == "0":
        return "0", "0", []

    edited_activity_data = {
        "activity_id": new_activity_id,
        "activity_name": new_activity_name,
        "organizer": new_organizer,
        "member_limit": new_member_limit,
        "enrolled": new_enrolled,
        "class_time": new_class_time,
        "class_room": new_classroom,
        "date_from": new_date_from,
        "date_due": new_date_due,
    }

    return edited_activity_data, target_activity_id, required_equipment


def edit_activity_process(activity_data: dict):
    edited_activity_data, target_activity_id, required_equipment = get_edited_activity_data(
        activity_data
    )
    if edited_activity_data == "0" and target_activity_id == "0":
        return "0"

    success, errors = update_activity_record(
        edited_activity_data,
        target_activity_id,
        activity_data,
        required_equipment=required_equipment,
    )
    if not success:
        print("\n【修改失敗】未滿足以下條件：")
        for err in errors:
            print(f"  - {err}")
        print()
        return "0"

    print(f"\n活動 {target_activity_id} 資料已成功更新！\n")
    return "1"