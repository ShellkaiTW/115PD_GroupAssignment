import json

def get_student_data():
    with open("data.json", "r", encoding="utf-8") as file:
        student_data = json.load(file)
    return student_data

def push_student_data(student_data):
    with open("data.json", "w", encoding="utf-8") as file:
        json.dump(student_data, file, indent = 2)

def get_edited_student_data():
    print("請依照指示輸入學生資料，留空為不修改\n")
    target_student_id = input("請輸入欲修改之學生學號（必填）：\n")
    
    if target_student_id == "":
        print("學號不可為空，請重新輸入\n\n")
        return get_edited_student_data()
        
    if not search_student_id(target_student_id, get_student_data()):
        print("學生不存在於現有名單中，請重新輸入\n\n")
        return get_edited_student_data()

    new_student_id = input("請輸入該學生之新學號：\n")
    if search_student_id(new_student_id, get_student_data()):
        if new_student_id == target_student_id:
            new_student_id = ""
        else:
            print(f"此學號 {new_student_id} 已存在學生，請先修改該學生之學號後重試")
            return get_edited_student_data

    new_student_name = input("請輸入該學生之新姓名：\n")
    new_student_department = input("請輸入該學生之新系所：\n")
    
    new_course_ids = []
    while True:
        input_course_id = input("請輸入已修課程編號，輸入0則結束輸入：\n")
        if input_course_id == "0":
            break
        elif input_course_id == "":
            new_course_ids = ""
            break
        else:
            new_course_ids.append(input_course_id)


    new_activity_ids = []
    while True:
        input_activity_id = input("請輸入活動編號，輸入0則結束輸入：\n")
        if input_activity_id == "0":
            break
        elif input_activity_id == "":
            new_activity_ids = ""
            break
        else:
            new_activity_ids.append(input_activity_id)
    
    new_credits_max = input("請輸入學分上限：\n")
    new_credits_min = input("請輸入學分下限：\n")
    while new_credits_max != "" and new_credits_min != "" and int(new_credits_min) > int(new_credits_max):
        new_credits_max = input("下限不可大於上限，請重新輸入上限")
        new_credits_min = input("請重新輸入下限")

    edited_student_data = {
        "student_id": new_student_id, 
        "name": new_student_name, 
        "department": new_student_department, 
        "enrolled_class": new_course_ids,
        "activity_id": new_activity_ids, 
        "credits_min": new_credits_min,
        "credits_max": new_credits_max
    }

    return edited_student_data, target_student_id

def search_student_id(student_id, student_data):
    return any(student_record["student_id"] == student_id for student_record in student_data["students"])

def update_student_record(edited_student_data: dict, target_student_id: str, student_data: dict):
    print(edited_student_data)
    
    valid_updates = {key: value for key, value in edited_student_data.items() if value != ""}

    for student_record in student_data["students"]:
        if student_record.get("student_id") == target_student_id:
            student_record.update(valid_updates)
            break
            
    print(student_data)
    push_student_data(student_data)

if __name__ == "__main__":
    student_data = get_student_data()
    edited_student_data, target_student_id = get_edited_student_data()
    update_student_record(edited_student_data, target_student_id, student_data)
