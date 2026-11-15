
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent

sys.path.append(str(PROJECT_ROOT))
sys.path.append(str(PROJECT_ROOT / "f1_edit"))
sys.path.append(str(PROJECT_ROOT / "f1_delete"))
sys.path.append(str(PROJECT_ROOT / "F1_search"))
sys.path.append(str(PROJECT_ROOT / "f1_search"))
sys.path.append(str(PROJECT_ROOT / "f2_courses_selection"))
sys.path.append(str(PROJECT_ROOT / "f3_timetable"))

sys.path.append(str(PROJECT_ROOT / "f5"))

from general_fun import clear_screen

# F1 查詢模組
try:
    from F1_search.menu import search_menu
except ImportError:
    search_menu = None

# F1 新增、編輯、刪除模組
from f1_add.menu import add_ui
from f1_edit.edit_menu import edit_menu
from f1_delete.f1_del_model import del_ui

# F2 加選課程模組
from f2_courses_selection.menu import system_ui

# F3 個人課表模組
from f3_timetable.timetable_menu import timetable_menu

# F3 空堂查詢控制器
from f3_timetable.f3_featureHandle import f3_handle

from f4_cancel.f4_cancel import del_ui as cancel_activity_ui

from f5.f5_menu import run_f5_menu


def main():
    while True:
        clear_screen()

        print("\n=========================================")
        print("    國立臺北科技大學 選課排課系統")
        print("=========================================")
        print("[1] 查詢模組 (Search)")
        print("[2] 新增模組 (Add)")
        print("[3] 編輯模組 (Edit)")
        print("[4] 刪除模組 (Delete)")
        print("[5] 加選課程 (Course Selection)")
        print("[6] 個人課表 (Timetable)")
        print("[7] 空堂與時段查詢 (Free Slot)")
        print("[8] 活動資料取消 (Cancel Activity)")
        print("[9] 多條件課程篩選 (Course Filter)")
        print("[0] 結束系統")
        print("=========================================")

        choice = input("請選擇功能代號 (0-9):").strip()

        if choice == "1":
            clear_screen()
            if search_menu:
                search_menu()
            else:
                print("【提示】未找到查詢選單，請確認 F1_search/menu.py。")
                input("\n按 Enter 返回主選單...")

        elif choice == "2":
            clear_screen()
            add_ui()

        elif choice == "3":
            clear_screen()
            edit_menu()

        elif choice == "4":
            clear_screen()
            del_ui()

        elif choice == "5":
            clear_screen()
            system_ui()
            input("\n按 Enter 返回主選單...")

        elif choice == "6":
            clear_screen()
            timetable_menu()

        elif choice == "7":
            clear_screen()
            f3_handle()
            input("\n按 Enter 返回主選單...")

        elif choice == "8":
            clear_screen()
            cancel_activity_ui()

        elif choice == "9":
            clear_screen()
            run_f5_menu()

        elif choice == "0":
            clear_screen()
            print("系統已安全關閉，感謝使用！")
            sys.exit(0)

        else:
            print("無效代號，請重新選擇。")
            input("\n按 Enter 返回主選單...")


if __name__ == "__main__":
    main()

