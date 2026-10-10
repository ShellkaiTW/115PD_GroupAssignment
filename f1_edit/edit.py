import json


# ---------test area---------
def getStuData():
    with open("stuData.json", "r", encoding = "utf-8") as f:
        stuData = json.load(f)
    return stuData

def pushStuData(stuData):
    with open("stuData.json", "w", encoding="utf-8") as f:
        json.dump(stuData, f)
# ---------test area----------

def getEditStuData():
    print("請依照指示輸入學生資料，留空為不修改\n")
    stu_id = input("請輸入欲修改之學生學號（必填）：\n")
    if stu_id == "":
        print("學號不可為空，請重新輸入\n\n")
        return getEditStuData()
    if not search_stu_id(stu_id, getStuData()):
        print("學生不存在於現有名單中，請重新輸入\n\n")
        return getEditStuData()

    new_stu_id = input("請輸入該學生之新學號：\n")
    if search_stu_id(new_stu_id, getStuData()):
        if new_stu_id == stu_id:
            new_stu_id = ""
        else:
            print(f"此學號 {new_stu_id} 已存在學生，請先修改該學生之學號後重試")
            return getEditStuData

    
    stu_name = input("請輸入該學生之新姓名：\n")
    stu_department = input("請輸入該學生之新系所：\n")
    
    stu_selected_course_id = []
    while True:
        input_id = input("請輸入已修課程編號，輸入0則結束輸入：\n")
        if input_id == "0":
            break
        elif input_id == "":
            stu_selected_course_id = ""
            break
        else:
            stu_selected_course_id.append(input_id)
    
    stu_credit_limit = input("請輸入學分上限：\n")

    stu_data = {"student_id":new_stu_id, "name":stu_name, "department":stu_department, "selected_course_id":stu_selected_course_id, "credit_limit": stu_credit_limit}

    return stu_data, stu_id


def search_stu_id(stu_id, stuData):
    return any(d["student_id"] == stu_id for d in stuData["students"])

def editMain(editStuData:dict, editStuId:str ,stuData:dict):
    print(editStuData)
    valid_update = {k: v for k, v in editStuData.items() if v != ""}

    for d in stuData["students"]:
        if d.get("student_id") == editStuId:
            d.update(valid_update)
            break
            
    print(stuData)
    

stuData = getStuData()
editStuData, stu_id = getEditStuData()
editMain(editStuData, stu_id, stuData)