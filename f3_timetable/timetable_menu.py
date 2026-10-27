import timetable

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(PROJECT_ROOT))

from general_fun import load_json, clear_screen
from f3_featureHandle import f3_handle

def timetable_menu():

    while True:
        print("\n==== 學生課表與排程系統 ====")
        print("[1] 舊版獨立生成課表功能")
        print("[2] 進入 F3 整合模組 (排程與空堂查詢)")
        print("[0] 離開系統")

        choice = input("請選擇功能：").strip()

        if choice == "1":
            print("====生成學生課表====")
            data = load_json("data.json")
            if not data:
                print("錯誤：無法載入 data.json！")
                input("按下 Enter 繼續...")
                clear_screen()
                continue
            student_id = input("請輸入學號，或按 Enter 離開：\n")

            if student_id == "":
                clear_screen()
                continue
            in_data = False



            for student_record in data["students"]:
                if student_record.get("student_id") == student_id:
                    in_data = True
                    timetable.process(data, student_record)
                    input("已完成生成課表，按下 Enter 繼續...")
                    clear_screen()
                    break
                    
            if not in_data:
                print("找不到該學生之資料")
                input("按下 Enter 重新輸入...\n")
                clear_screen()
                continue

        elif choice == "2":
            clear_screen()
            f3_handle()
            clear_screen()

        elif choice == "0":
            print("感謝使用，系統結束。")
            break

        else:
            print("【輸入錯誤】請輸入正確選項！")
            input("按下 Enter 重新輸入...")
            clear_screen()
    


if __name__ == "__main__":
    timetable_menu()
