import timetable

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(PROJECT_ROOT))

from general_fun import load_json, clear_screen


def timetable_menu():
    data = load_json("data.json")

    while True:
        print("====生成學生課表====")
        student_id = input("請輸入學號，或按 Enter 離開：\n")

        if student_id == "":
            break

        for student_record in data["students"]:
            if student_record.get("student_id") == student_id:
                timetable.process(student_record)
                break
            else:
                print("找不到該學生之資料")
                input("按下 Enter 重新輸入...")
                clear_screen()
                continue
        input("已完成生成課表，按下 Enter 繼續...")
        clear_screen()

if __name__ == "__main__":
    timetable_menu()