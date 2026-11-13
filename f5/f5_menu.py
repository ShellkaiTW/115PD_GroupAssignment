import json
import os
import sys

# 將專案根目錄與當前 f5 資料夾加入 sys.path，確保從哪裡執行都不會找不到模組
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(CURRENT_DIR)
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

import f5_filter

JSON_PATH = os.path.join(ROOT_DIR, "data.json")


def get_all_data():
    """從根目錄讀取完整的 data.json 資料"""
    try:
        with open(JSON_PATH, "r", encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        print(f"【錯誤】找不到資料檔：{JSON_PATH}")
        return {"students": [], "courses": [], "activities": []}
    except json.JSONDecodeError:
        print(f"【錯誤】資料檔格式損毀：{JSON_PATH}")
        return {"students": [], "courses": [], "activities": []}


def run_f5_menu():
    """F5 多條件課程篩選與可行性檢查子選單"""
    while True:
        print("\n" + "=" * 38)
        print("   F5 多條件課程篩選與可行性檢查模組")
        print("=" * 38)
        print("1. 指定現有學生進行篩選 (自動帶入學分上下限)")
        print("2. 自訂選課條件進行篩選")
        print("0. 返回主選單")
        print("=" * 38)

        choice = input("請選擇功能代號 (0-2)：\n").strip()

        if choice == "1":
            print("\n>> 進入【指定學生課程篩選】...")
            full_data = get_all_data()
            f5_filter.filter_by_student_process(full_data)

        elif choice == "2":
            print("\n>> 進入【自訂條件課程篩選】...")
            full_data = get_all_data()
            f5_filter.filter_by_custom_process(full_data)

        elif choice == "0":
            print("\n返回主選單...")
            break

        else:
            print("\n【錯誤】無效的代號，請重新輸入！")


if __name__ == "__main__":
    run_f5_menu()
