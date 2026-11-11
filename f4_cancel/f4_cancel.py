import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(PROJECT_ROOT))

from general_fun import load_json, save_json, clear_screen

def del_ui():
    while True:
        data = load_json("data.json")
        
        print("\n=== 活動資料取消 ===")
        activity_list = [f"{s['activity_id']} - {s['activity_name']}" for s in data.get('activities', [])]
        print(f"當前活動清單：{', '.join(activity_list)}")
        print("\n輸入 exit 可返回主菜單")
        del_actid = input("請輸入要刪除的活動：")
        if del_actid == '':
            clear_screen()
            print("請輸入內容！")
            continue
        elif del_actid == 'exit' or del_actid == 'EXIT':
            return
        
        print(del_activity(del_actid, data))

def del_activity(mydel: str, data):
    clear_screen()
    
    stu_list = data.get('students',[])
    for student in stu_list:
        if mydel in student.get('activity_id',[]):
            student['activity_id'].remove(mydel)
            print(f"正在將學生 { student['student_id'] } 從活動 { mydel } 中移除...")

    a_list = data.get('activities',[])
    for i, activity in enumerate(a_list):
        if activity.get('activity_id') == mydel:
            del a_list[i]
            save_json("data.json", data)
            return f"已刪除活動 { mydel }"
    clear_screen()
    return f"未找到活動 { mydel } 或是已被刪除"

if __name__ == "__main__":
    clear_screen()
    del_ui()