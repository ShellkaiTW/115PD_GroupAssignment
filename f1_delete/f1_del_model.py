'''
注意！該目錄下的 data.json 為測試用的假資料！
'''
import json
import os

def del_ui():
    while True:
        with open('data.json', 'r', encoding='utf-8') as f:
            data = json.load(f)

        print("=== 資料刪除 ===\n[1] 學生資料\n[2] 課程資料")
        del_type = input("請選擇要刪除的資料類型：")

        if (del_type == "1"):
            os.system("cls")
            stu_list = [f"{s['student_id']} - {s['name']}" for s in data.get('students', [])]
            print(f"=== 刪除學生資料 ===\n當前學生清單：{', '.join(stu_list)}")
            del_stuid = input("請輸入要刪除的學生學號：")
            print(del_student(del_stuid, data))
            break
        elif (del_type == "2"):
            os.system("cls")
            c_list = [f"{s['course_id']} - {s['course_name']}" for s in data.get('courses', [])]
            print(f"=== 刪除課程資料 ===\n當前課程清單：{', '.join(c_list)}")
            del_cid = input("請輸入要刪除的課程課號：")
            print(del_course(del_cid, data))
            break
        else:
            os.system("cls")
            print("輸入錯誤！請重新輸入\n")

def savejson(data):
    with open('data.json', 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii = False, indent = 2)

def del_student(mydel: str, data):
    stu_list = data.get('students',[])
    for i, student in enumerate(stu_list):
        if student.get('student_id') == mydel:
            del stu_list[i]
            savejson(data)
            return f"已刪除學生 { mydel }"
    return f"未找到學生 {mydel} 或是已被刪除"

def del_course(mydel: str, data):
    stu_list = data.get('students',[])
    for student in stu_list:
        if mydel in student.get('enrolled_class',[]):
            return f"課程 {mydel} 未刪除，因為有學生已選該課程"

    c_list = data.get('courses',[])
    for i, course in enumerate(c_list):
        if course.get('course_id') == mydel:
            del c_list[i]
            savejson(data)
            return f"已刪除課程 { mydel }"
    return f"未找到課程 { mydel } 或是已被刪除"

if __name__ == "__main__":
    os.system("cls")
    del_ui()