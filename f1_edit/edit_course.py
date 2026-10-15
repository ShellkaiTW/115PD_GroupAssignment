import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(PROJECT_ROOT))

from general_fun import credit_input, class_time_input

def get_edited_course_data(course_data):
    target_course_id = input("請輸入欲修改的課程代碼：\n")
    
    while target_course_id == "":
        target_course_id = input("課程代碼不可留空，請重新輸入：\n")

    while not is_course_id_in_data(target_course_id, course_data):
        target_course_id = input("此課程不存在於現有資料庫，請重新輸入：\n")

    new_course_id = input("請輸入該課程之新課程編號：\n")
    if is_course_id_in_data(new_course_id, course_data):
        if new_course_id == target_course_id:
            target_course_id = ""
        else:
            print(f"此課程代碼{new_course_id}已存在課程，請先修改後重試\n")
            return get_edited_course_data(course_data)
    
    new_course_name = input("請輸入新課程名稱：\n")

    new_credits = credit_input("請輸入課程新學分數：\n")
    """
    此處應加入學分檢核(檢查有沒有學生因學分改變受影響，去validator寫函數)
    """
    
    new_teacher = input("請輸入新教師姓名：\n")
    """
    此處應加入教師衝堂檢核(去general func寫函數)
    """

    new_member_limit = int(input())
    """
    此處應加入:
    1. 教室容積檢查(如果data有要新增這個資料的話)
    2. 人數限制有沒有影響到原本有修這堂課的學生
    3. 人數數字格式檢查
    """

    new_class_time = class_time_input("請輸入新課程時段：\n")








def is_course_id_in_data(course_id, course_data):
    return any(course_record["course_id"] == course_id for course_record in course_data["courses"])

def edit_course_process():
    ...
