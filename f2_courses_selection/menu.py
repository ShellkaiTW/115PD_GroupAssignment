'''
該模組會將選課成功的結果寫入 JSON
測試前請確保 Terminal 工作目錄在 f2_courses_selection 資料夾下
避免修改到專案根目錄下的 JSON
'''

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(PROJECT_ROOT))

from courses_selection import check_conflict, print_result
from general_fun import load_json, clear_screen, build_credit_map, get_student_courses, add_course_and_save

def get_credits(data, stu_id, new_c_id):
    credits = []

    courses_data = data.get("courses", [])
    students_data = data.get("students", [])

    credit_map = build_credit_map(courses_data)
    enrolled_courses = get_student_courses(students_data, stu_id) or []
    credits.append(sum(credit_map.get(c_id, 0) for c_id in enrolled_courses))

    new_course_credit = credit_map.get(new_c_id, 0)
    credits.append(credits[0] + new_course_credit)

    return credits

def get_max_credits(data, stu_id):
    students_data = data.get("students", [])
    for student in students_data:
            if student.get("student_id") == stu_id:
                return student.get("credits_max", [])


'''
目前專案已透過 JSON file 當作資料庫
故暫不實作讓使用者輸入目前已選課程、活動及教室配置
直接讓程式從 JSON 比對使用者資料
'''
def system_ui():
    print("=== 學生選課系統 ===")
    stu_id = input("請輸入學號：")
    new_c_id = input("請輸入欲加選課程代號：")

    clear_screen()

    data = load_json("data.json")

    credits = get_credits(data, stu_id, new_c_id)
    result = check_conflict(data, stu_id, new_c_id)

    print_result(data, result, stu_id, credits)

    if result and result[0] == 0:
        # 檢查學分是否超過上限
        max_credits = int(get_max_credits(data, stu_id))
        
        if credits[1] <= max_credits:
            # 衝堂檢查與學分檢查都通過，寫入資料庫
            add_course_and_save(data, "data.json", stu_id, new_c_id)
            print("\n系統提示：已成功將資料寫入資料庫！")

if __name__ == "__main__":
    system_ui()