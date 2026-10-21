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
from general_fun import get_student_courses, get_student_actvities, build_time_map, find_time_overlap

def check_conflict(data: Dict[str, Any], stu_id: str, new_c_id: str) -> Union[List[str], str]:

    students_data = data.get("students", [])
    courses_data = data.get("courses", [])
    activities_data = data.get("activities", [])
    
    c_time_map = build_time_map(courses_data, "course")
    a_time_map = build_time_map(activities_data, "activity")

    if new_c_id not in c_time_map:
        return f"錯誤：系統中找不到欲加選的課程 {new_c_id}"
        
    enrolled_courses = get_student_courses(students_data, stu_id)
    enrolled_activities = get_student_actvities(students_data, stu_id)
    
    if enrolled_courses is None and enrolled_activities is None: # 踩坑：None 不等於 []，所以即使學生未選課也不會觸發
        return f"錯誤：系統中找不到學生 {stu_id}"

    new_c_times = c_time_map[new_c_id] # 找出欲選課程的上課時間
    conflicts = []

    # 將需要比對的項目打包：[已選清單, 對應的時間字典]
    items_to_check = [[enrolled_courses, c_time_map], [enrolled_activities, a_time_map]]

    # 衝堂比對
    for enrolled_ids, time_map in items_to_check:
        for enrolled_id in enrolled_ids:
            enrolled_times = time_map.get(enrolled_id, [])
            
            # 呼叫比對函式
            overlap = find_time_overlap(new_c_times, enrolled_times)
            
            if overlap:
                overlap_str = ", ".join(overlap)
                conflicts.append([new_c_id, enrolled_id, [overlap_str]])
    
            
    # 回傳結果
    if not conflicts:
        return "課程無衝堂，可以進行加選！"
        
    return conflicts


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
      "course_id": ["CS101", "MS101"],
      "activity_id": ["Act04", "Act05"]
    }
  ],
  "courses": [
    {
      "course_id": "CS101",
      "course_name": "Python程式設計",
      "class_time": ["12", "13", "14"]
    },
    {
      "course_id": "MS101",
      "course_name": "材料科學",
      "class_time": ["21", "22", "23"]
    },
    {
      "course_id": "EE101",
      "course_name": "基本電學",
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
    if isinstance(result, list):
        for msg in result: print(msg)
    else:
        print(result)