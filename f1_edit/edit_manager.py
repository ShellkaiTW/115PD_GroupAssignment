import json
import edit_student
import edit_course


def get_overall_data():
    with open("data.json", "r", encoding="utf-8") as f:
        return json.load(f)

def save_overall_data(data):
    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(data, f,ensure_ascii = False ,indent = 2)

def edit_menu():
    while True:
        print("請選擇需要修改的資料類型代號：\n")
        print("1. 編輯學生資料")
        print("2. 編輯課程資料")
        print("0. 返回主選單")
        
        choice = input()
        
        if choice == "1":
            full_data = get_overall_data()

            edit_student.edit_student_process(full_data)

            save_overall_data(full_data)

        elif choice == "2":
            full_data = get_overall_data()

            edit_course.edit_course_process(full_data)

            save_overall_data(full_data)
            

        elif choice == "0":
            print("返回主選單\n")
            break


if __name__ == "__main__":
    edit_menu()