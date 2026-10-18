import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(PROJECT_ROOT))

from .course_add import course_add
from .student_add import student_add
from general_fun import clear_screen

def add_ui():
    while True:
        print("\n=== 資料新增 ===\n[0] 返回主菜單\n[1] 學生資料\n[2] 課程資料")
        add_type = input("請選擇要新增的資料類型：")

        if (add_type == "0"):
            return
        elif (add_type == "1"):
            clear_screen()
            student_add()
        elif (add_type == "2"):
            clear_screen()
            course_add()
        else:
            clear_screen()
            print("輸入錯誤！請重新輸入\n")