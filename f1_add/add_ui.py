import course_add
import student_add

def ui_printList():
    print("進入新增功能")
    print("[0]: 離開功能")
    print("[1]: 新增學生資料")
    print("[2]: 新增課程資料")

def add_ui(ls_classroom: list, ls_courses: list, ls_students: list, debug = False):
    ui_printList()
    select = input("請輸入索引進入功能模式: ")
    while select != "0":
        if select == '1': course_add.course_add(ls_classroom, ls_courses)
        elif select == '2': student_add.student_add(ls_courses, debug)
        else: print("輸入不符規範，請再試一次。")
        select = input("請輸入索引進入功能模式: ")
    return 0