import unicodedata


def _display_width(text: str) -> int:
    """計算字串在終端機的顯示寬度（中文字算 2 格，英數算 1 格）。"""
    return sum(2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1 for ch in str(text))


def _pad_center(text: str, width: int) -> str:
    """將包含中英文的字串置中對齊至指定終端機顯示寬度。"""
    text = str(text)
    cur_w = _display_width(text)
    if cur_w >= width:
        res = ""
        w = 0
        for ch in text:
            ch_w = 2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1
            if w + ch_w > width:
                break
            res += ch
            w += ch_w
        return res + " " * (width - w)
    pad_total = width - cur_w
    left_pad = pad_total // 2
    right_pad = pad_total - left_pad
    return " " * left_pad + text + " " * right_pad


def fetch_course(data: dict, student_record: dict) -> list:
    """
    從 student_record 取出該學生的已選 course_id 清單，
    並從 data["courses"] 中將對應課程資料格式化後回傳。
    """
    if isinstance(student_record, str):
        student_record = next(
            (s for s in data.get("students", []) if str(s.get("student_id")) == student_record),
            {},
        )

    selected_ids = student_record.get("course_id", [])
    course_map = {c.get("course_id"): c for c in data.get("courses", [])}

    formatted_courses = []
    for cid in selected_ids:
        course = course_map.get(cid)
        if course:
            formatted_courses.append({
                "type": "課程",
                "id": course.get("course_id", ""),
                "name": course.get("course_name", ""),
                "credits": int(course.get("credits", 0)),
                "teacher": course.get("teacher", ""),
                "class_room": course.get("class_room", ""),
                "class_time": [str(t).strip() for t in course.get("class_time", [])],
                "is_required": "必修" if course.get("is_required") == 1 else "選修",
            })

    return formatted_courses


def fetch_activity(data: dict, student_record: dict) -> list:
    """
    從 student_record 取出該學生的已參加 activity_id 清單，
    並從 data["activities"] 中將對應活動資料格式化後回傳。
    """
    if isinstance(student_record, str):
        student_record = next(
            (s for s in data.get("students", []) if str(s.get("student_id")) == student_record),
            {},
        )

    selected_ids = student_record.get("activity_id", [])
    activity_map = {a.get("activity_id"): a for a in data.get("activities", [])}

    formatted_activities = []
    for aid in selected_ids:
        activity = activity_map.get(aid)
        if activity:
            formatted_activities.append({
                "type": "活動",
                "id": activity.get("activity_id", ""),
                "name": activity.get("activity_name", ""),
                "organizer": activity.get("organizer", ""),
                "class_room": activity.get("class_room", ""),
                "class_time": [str(t).strip() for t in activity.get("class_time", [])],
                "date_from": activity.get("date_from", ""),
                "date_due": activity.get("date_due", ""),
            })

    return formatted_activities


def show_timetable(courses: list, activities: list = None, student_record: dict = None):
    """
    接收已格式化的課程與活動資料，並印出週課表（星期 1-7、節次 1-9, a, b, c）、
    教室資訊、空堂標示，以及已選總學分數與活動數統計。
    """
    if isinstance(courses, dict):
        student_record = courses.get("student", student_record)
        activities = courses.get("activities", [])
        courses = courses.get("courses", [])
    if activities is None:
        activities = []

    days = ["1", "2", "3", "4", "5", "6", "7"]
    day_names = ["星期一", "星期二", "星期三", "星期四", "星期五", "星期六", "星期日"]
    periods = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "a", "b", "c"]

    grid = {(d, p): None for d in days for p in periods}

    for item in courses:
        for slot in item.get("class_time", []):
            if len(slot) >= 2:
                d, p = slot[0], slot[1].lower()
                if (d, p) in grid:
                    grid[(d, p)] = {
                        "title": item["name"],
                        "sub": f"@{item['class_room']}",
                    }

    for item in activities:
        for slot in item.get("class_time", []):
            if len(slot) >= 2:
                d, p = slot[0], slot[1].lower()
                if (d, p) in grid:
                    grid[(d, p)] = {
                        "title": f"[活]{item['name']}",
                        "sub": f"@{item['class_room']}",
                    }

    col_w = 14
    period_col_w = 6
    sep_line = "+" + "-" * period_col_w + ("+" + "-" * col_w) * len(days) + "+"

    print("\n" + "=" * len(sep_line))
    if isinstance(student_record, dict) and student_record:
        print(
            f" 學生課表｜學號：{student_record.get('student_id', '')}  "
            f"姓名：{student_record.get('name', '')}  "
            f"系級：{student_record.get('department', '')}"
        )
    else:
        print(" 學生每週課表")
    print("=" * len(sep_line))

    header = "|" + _pad_center("節次", period_col_w)
    for d_name in day_names:
        header += "|" + _pad_center(d_name, col_w)
    header += "|"
    print(sep_line)
    print(header)
    print(sep_line)

    for p in periods:
        row_line1 = "|" + _pad_center(f"第{p.upper()}節", period_col_w)
        row_line2 = "|" + _pad_center("", period_col_w)

        for d in days:
            cell = grid[(d, p)]
            if cell is None:
                row_line1 += "|" + _pad_center("---", col_w)
                row_line2 += "|" + _pad_center("", col_w)
            else:
                row_line1 += "|" + _pad_center(cell["title"], col_w)
                row_line2 += "|" + _pad_center(cell["sub"], col_w)

        row_line1 += "|"
        row_line2 += "|"
        print(row_line1)
        print(row_line2)
        print(sep_line)

    total_credits = sum(c.get("credits", 0) for c in courses)
    print(f"【統計資訊】已選課程數：{len(courses)} 門 ｜ 已選總學分數：{total_credits} 學分 ｜ 已參加活動數：{len(activities)} 項")

    if courses:
        print("\n【已選課程明細】")
        for c in courses:
            times_str = ",".join(c["class_time"])
            print(f"  - [{c['id']}] {c['name']} ({c['is_required']} / {c['credits']}學分)｜教師：{c['teacher']}｜時段：{times_str}｜教室：{c['class_room']}")
    else:
        print("\n【已選課程明細】目前無已選課程")

    if activities:
        print("\n【已參加活動明細】")
        for a in activities:
            times_str = ",".join(a["class_time"])
            print(f"  - [{a['id']}] {a['name']}｜主辦：{a['organizer']}｜時段：{times_str}｜教室：{a['class_room']}｜日期：{a['date_from']}~{a['date_due']}")
    else:
        print("\n【已參加活動明細】目前無已參加活動")
    print()


def process(data: dict, student_record: dict):
    """
    提供給 timetable_menu 呼叫的主流程函式：
    1. 接收整個 data 字典與該學生的字典 student_record ({"student_id": ..., ...})
    2. 呼叫 fetch_course 與 fetch_activity 取得格式化後的課程與活動資料
    3. 將收到的資料傳給 show_timetable 印出課表
    4. return 回上層 menu
    """
    formatted_courses = fetch_course(data, student_record)
    formatted_activities = fetch_activity(data, student_record)

    show_timetable(formatted_courses, formatted_activities, student_record)
    return