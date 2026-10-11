import json
import os

try:
    from f1_delete.f1_del_model import del_student, del_course
except Exception:
    try:
        from f1_del_model import del_student, del_course
    except Exception:
        del_student = None
        del_course = None

try:
    from f1_query import course as query_course, student as query_student
except Exception:
    query_course = None
    query_student = None

try:
    from f1_edit.edit_manager import edit_menu
except Exception:
    edit_menu = None

try:
    from f1_edit.edit_course import edit_course_record
except Exception:
    edit_course_record = None

try:
    from f1_create import add_course_record, add_student_record
except Exception:
    add_course_record = None
    add_student_record = None


def load_data(filepath="data.json") -> dict:
    if os.path.exists(filepath):
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {
        "courses": [],
        "students": [],
        "classrooms": []
    }


def save_data(data: dict, filepath="data.json"):
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def execute_action(action: str, target: str, payload: dict, data: dict) -> dict:
    courses = data.get("courses", [])
    students = data.get("students", [])

    if target == "course":
        c_id = payload.get("course_id")

        if action == "add":
            if add_course_record:
                return add_course_record(payload, data)
            if not c_id:
                return {"success": False, "message": "課號不可為空"}
            if any(c.get("course_id") == c_id for c in courses):
                return {"success": False, "message": f"課程課號 {c_id} 已存在"}
            courses.append(payload)
            save_data(data)
            return {"success": True, "message": f"課程 {c_id} 新增成功", "result": payload}

        elif action == "edit":
            if edit_course_record:
                return edit_course_record(payload, data)
            for c in courses:
                if c.get("course_id") == c_id:
                    c.update({k: v for k, v in payload.items() if v != "" and k != "course_id"})
                    save_data(data)
                    return {"success": True, "message": f"課程 {c_id} 修改成功", "result": c}
            return {"success": False, "message": f"找不到欲修改的課程 {c_id}"}

        elif action == "delete":
            if del_course:
                msg = del_course(c_id, data)
                return {"success": "已刪除" in msg, "message": msg}
            return {"success": False, "message": "刪除模組未載入"}

        elif action == "query":
            if query_course:
                res = query_course(
                    course_list=courses,
                    course_id=payload.get("course_id"),
                    course_name=payload.get("course_name")
                )
                return {"success": True, "message": f"查詢到 {len(res)} 門課程", "result": res}
            return {"success": False, "message": "查詢模組未載入"}

    elif target == "student":
        s_id = payload.get("student_id")

        if action == "add":
            if add_student_record:
                return add_student_record(payload, data)
            if not s_id:
                return {"success": False, "message": "學號不可為空"}
            if any(s.get("student_id") == s_id for s in students):
                return {"success": False, "message": f"學號 {s_id} 已存在"}
            students.append(payload)
            save_data(data)
            return {"success": True, "message": f"學生 {s_id} 新增成功", "result": payload}

        elif action == "delete":
            if del_student:
                msg = del_student(s_id, data)
                return {"success": "已刪除" in msg, "message": msg}
            return {"success": False, "message": "刪除模組未載入"}

        elif action == "query":
            if query_student:
                res = query_student(
                    student_list=students,
                    student_id=payload.get("student_id"),
                    student_name=payload.get("name")
                )
                return {"success": True, "message": f"查詢到 {len(res)} 名學生", "result": res}
            return {"success": False, "message": "查詢模組未載入"}

    return {"success": False, "message": "未知的指令或對象"}


def show_menu():
    print("\n" + "=" * 42)
    print("      選課管理系統 - F1 模組整合介面")
    print("=" * 42)
    print(" [1] 查詢資料 (Query)")
    print(" [2] 新增資料 (Add)")
    print(" [3] 修改資料 (Edit)")
    print(" [4] 刪除資料 (Delete)")
    print(" [0] 離開系統")
    print("=" * 42)


def handle_add_cli(data: dict):
    print("\n--- 新增模式 ---")
    t = input("選擇新增類型 [1] 課程 [2] 學生：").strip()
    if t == "1":
        cid = input("請輸入課號: ").strip()
        name = input("請輸入課程名稱: ").strip()
        teacher = input("請輸入授課教師: ").strip()
        classroom = input("請輸入教室 (留空可跳過): ").strip()
        limit = input("請輸入人數上限: ").strip()
        payload = {
            "course_id": cid,
            "course_name": name,
            "teacher": teacher,
            "classroom": classroom,
            "enrolled": 0,
            "member_limit": int(limit) if limit.isdigit() else 30
        }
        res = execute_action("add", "course", payload, data)
        print(f"結果：{res['message']}")
    elif t == "2":
        sid = input("請輸入學號: ").strip()
        name = input("請輸入學生姓名: ").strip()
        dept = input("請輸入系所: ").strip()
        payload = {
            "student_id": sid,
            "name": name,
            "department": dept,
            "enrolled_class": []
        }
        res = execute_action("add", "student", payload, data)
        print(f"結果：{res['message']}")


def handle_edit_cli(data: dict):
    print("\n--- 修改模式 ---")
    print(" [1] 進入修改選單 (edit_manager)")
    print(" [2] 獨立修改課程")
    choice = input("請選擇操作項目：").strip()

    if choice == "1":
        if edit_menu:
            try:
                edit_menu(data)
            except Exception as e:
                print(f"執行修改選單發生例外：{e}")
        else:
            print("尚未偵測到 edit_manager 模組。")
    elif choice == "2":
        cid = input("請輸入欲修改的課號: ").strip()
        new_name = input("請輸入新課程名稱 (留空不修改): ").strip()
        new_teacher = input("請輸入新授課教師 (留空不修改): ").strip()
        payload = {
            "course_id": cid,
            "course_name": new_name,
            "teacher": new_teacher
        }
        res = execute_action("edit", "course", payload, data)
        print(f"結果：{res['message']}")


def run_cli(data: dict):
    while True:
        show_menu()
        choice = input("請選擇功能項目 (0-4)：").strip()

        if choice == "1":
            print("\n--- 查詢模式 ---")
            t = input("查詢目標 [1] 課程 [2] 學生：").strip()
            if t == "1":
                cid = input("輸入課號關鍵字 (留空查全部)：").strip() or None
                res = execute_action("query", "course", {"course_id": cid}, data)
                print(f"查詢結果：{res.get('result', [])}")
            elif t == "2":
                sid = input("輸入學號關鍵字 (留空查全部)：").strip() or None
                res = execute_action("query", "student", {"student_id": sid}, data)
                print(f"查詢結果：{res.get('result', [])}")

        elif choice == "2":
            handle_add_cli(data)

        elif choice == "3":
            handle_edit_cli(data)

        elif choice == "4":
            print("\n--- 刪除模式 ---")
            t = input("刪除目標 [1] 課程 [2] 學生：").strip()
            if t == "1":
                cid = input("請輸入要刪除的課號：").strip()
                res = execute_action("delete", "course", {"course_id": cid}, data)
                print(f"結果：{res['message']}")
            elif t == "2":
                sid = input("請輸入要刪除的學號：").strip()
                res = execute_action("delete", "student", {"student_id": sid}, data)
                print(f"結果：{res['message']}")

        elif choice == "0":
            print("系統結束運作。")
            break
        else:
            print("無效輸入，請重新選擇！")


def main():
    system_data = load_data()
    run_cli(system_data)


if __name__ == "__main__":
    main()