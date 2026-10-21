import courses_selection

def selection_ui():
    print("=== 學生選課系統 ===")
    stu_id = int(input("請輸入學號："))
    c_id = int(input("請輸入欲加選課程代號："))
    
    '''
    目前專案已透過 JSON file 當作資料庫
    故暫不實作讓使用者輸入目前已選課程、活動及教室配置
    直接讓程式從 JSON 比對使用者資料
    '''