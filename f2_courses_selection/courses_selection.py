'''
DEVELOPER DEMO
目前可直接執行預覽，但還不可調用
'''

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(PROJECT_ROOT))

import json
from typing import List, Dict, Any, Union
from general_fun import get_student_courses, get_student_actvities, build_time_map, find_time_overlap, build_name_map, build_credit_map, format_time_codes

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

def check_conflict(data: Dict[str, Any], stu_id: str, new_c_id: str) -> Union[List[str], str]:

    students_data = data.get("students", [])
    courses_data = data.get("courses", [])
    activities_data = data.get("activities", [])
    
    c_time_map = build_time_map(courses_data, "course")
    a_time_map = build_time_map(activities_data, "activity")

    c_name_map = build_name_map(courses_data, "course")
    a_name_map = build_name_map(activities_data, "activity")

    if new_c_id not in c_time_map:
        return f"錯誤：系統中找不到欲加選的課程 {new_c_id}"
        
    enrolled_courses = get_student_courses(students_data, stu_id)
    enrolled_activities = get_student_actvities(students_data, stu_id)
    
    if enrolled_courses is None and enrolled_activities is None: # 踩坑：None 不等於 []，所以即使學生未選課也不會觸發
        return f"錯誤：系統中找不到學生 {stu_id}"

    if new_c_id in enrolled_courses:
        return f"錯誤：學生 {stu_id} 已加選過課程 {new_c_id}"

    new_c_times = c_time_map[new_c_id] # 找出欲選課程的上課時間
    new_c_name = c_name_map.get(new_c_id, "") # 找出欲加選課程的名稱
    new_c_display = f"{new_c_id} {new_c_name}".strip()

    conflicts = []

    # 將需要比對的項目打包：[已選清單, 對應的時間字典]
    items_to_check = [["課程", enrolled_courses, c_time_map, c_name_map], ["活動", enrolled_activities, a_time_map, a_name_map]]

    # 衝堂比對
    for item_type, enrolled_ids, time_map, name_map in items_to_check:
        for enrolled_id in enrolled_ids:
            enrolled_times = time_map.get(enrolled_id, [])
            
            # 呼叫比對函式
            overlap = find_time_overlap(new_c_times, enrolled_times)
            
            if overlap:
                enrolled_name = name_map.get(enrolled_id, "")
                enrolled_display = f"{enrolled_id} {enrolled_name}".strip()
                
                conflicts.append([new_c_display, enrolled_display, overlap, item_type])
    
            
    # 回傳結果
    if not conflicts:
        conflicts.extend([0, new_c_display])
        return conflicts
        
    return conflicts

def print_result(data, result, stu_id, credits):
    max_credits = int(get_max_credits(data, stu_id))
    
    # 成功的情況：result 格式為 [0, 'EE101 基本電學']
    if result and result[0] == 0 and credits[1] <= max_credits:
        print(f"學生：{stu_id}")
        print(f"欲加選：{result[1]}")
        print("選課結果：成功")
        print(f"目前學分：{credits[0]}")
        print(f"加選後學分：{credits[1]}")
        print(f"學分上限：{max_credits}")

    # 例外錯誤
    elif type(result) == str:
        print(result)

    elif credits[1] > max_credits:
        print(f"學生：{stu_id}")
        print(f"欲加選：{result[1]}")
        print("選課結果：失敗")
        print("原因：超過學分上限")
        print(f"目前學分：{credits[0]}")
        print(f"加選後學分：{credits[1]}")
        print(f"學分上限：{max_credits}")

    # 失敗的情況：result 格式為 [['欲選', '已選', ['14', '15'], '課程'], ...]
    else:
        # 第一筆資料的第一個元素就是欲加選的課程名稱
        new_c_display = result[0][0]

        print(f"學生：{stu_id}")
        print(f"欲加選：{new_c_display}")
        print("選課結果：失敗")
        
        # 利用 enumerate 來自動產生 1, 2, 3... 的衝突編號
        for i, conflict in enumerate(result, start=1):
            enrolled_display = conflict[1]
            overlap_times = conflict[2]      # 例如 ["14", "15"]
            item_type = conflict[3]          # "課程" 或 "活動"
            
            formatted_time = format_time_codes(overlap_times)
            
            print(f"衝突 {i}：{formatted_time}")
            if (item_type == "課程"):
              print(f"已選{item_type}：{enrolled_display}")
            elif (item_type == "活動"):
              print(f"已參加{item_type}：{enrolled_display}")
            
        print(f"目前學分：{credits[0]}")
        print(f"加選後學分：{credits[1]}")
        print(f"學分上限：{max_credits}")
        
'''
# ==========================================
# 測試執行區塊
# ==========================================

if __name__ == "__main__":
    json_string = """
{
  "students": [
    {
      "student_id": "114830025",
      "name": "葉同學",
      "course_id": ["MS101", "CS101"],
      "activity_id": ["Act04", "Act05"],
      "credits_max": 25
    }
  ],
  "courses": [
    {
      "course_id": "CS101",
      "course_name": "Python程式設計",
      "credits": 2,
      "class_time": ["12", "13", "14"]
    },
    {
      "course_id": "MS101",
      "course_name": "材料科學",
      "credits": 3,
      "class_time": ["21", "22", "23"]
    },
    {
      "course_id": "EE101",
      "course_name": "基本電學",
      "credits": 2,
      "class_time": ["14", "15"]
    }
  ],
  "activities": [
    {
      "activity_id": "Act04",
      "activity_name": "新起點國際交換生留學講座",
      "activity_time": ["53", "54"]
    },
    {
      "activity_id": "Act05",
      "activity_name": "PBL創新設計思考工作坊",
      "activity_time": ["14", "15", "16"]
    }
  ]
}
"""

    full_data = json.loads(json_string)

    result = check_conflict(full_data, "114830025", "EE101")
    credits = get_credits(full_data, "114830025", "EE101")
    print_result(full_data, result, "114830025", credits)

'''