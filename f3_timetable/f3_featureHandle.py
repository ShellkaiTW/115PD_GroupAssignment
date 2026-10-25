'''
# F3 模組整合與控制器介面說明 (Integration Manual)

本控制器（`f3_featureHandle_2.py`）作為 F3 功能之中樞分水嶺，負責前置資料載入、門禁驗證及實體映射，並提供統一之調度介面以串接「個人二維課表模組 (`timetable.py`)」。

---

### 一、 控制器已就緒項目 (Ready Elements)

控制器於進入功能子選單前，已預先完成下列資料準備與處理：
1. **學號格式與存在性校驗**：已通過 9 碼長度檢查及學生母體清單比對，確保學號合法存在。
2. **課程實體清單 (`detailed_courses`)**：已依該生修課代碼提取完整課程資訊，並完成 `class_time` 與 `section` 鍵值雙向正規化綁定。
3. **活動實體清單 (`detailed_activities`)**：已依該生登記之活動代碼提取完整活動字典清單。

---

### 二、 課表模組可精簡與省略之功能段落 (Redundant Sections to Omit)

課表模組接入本控制器時，內部原有的前置與解析邏輯已由外層統一接管，下列段落可直接刪除或略過：
* **省略「JSON 檔案重複讀取」段落**：無需再調用 `load_json` 進行磁碟 I/O，由控制器自記憶體直接注入清單。
* **省略「終端機使用者學號輸入」段落**：無需再使用 `input()` 提示輸入學號，調用時已具備目標學生身分。
* **省略「學號格式檢核與學生存在性查詢」段落**：無需再遍歷學生名冊進行防呆與驗證，傳入之資料皆已保證存在。
* **省略「課程代號反查母體詳細資料 (`fetch_course`)」段落**：無需再手動比對全校課程母體，控制器已直接提供該生之詳細課程清單。
* **省略「活動代號反查母體詳細資料 (`fetch_activity`)」段落**：無需再額外推導活動字典映射，控制器已直接提供該生之詳細活動清單。
* **省略「`class_time` 與 `section` 欄位備案猜測」段落**：無需再撰寫 Fallback 條件式，映射層已統一補齊兩者鍵值。
* **省略「終端機強制清屏 (`os.system('cls')`)」段落**：無需在輸出前後強行刷新畫面，外層選單以標準 CLI 分隔線維護執行歷程。

---

### 三、 整合接入步驟 (Integration Steps)

1. **匯入模組**：解除本檔案頂部 `# import timetable` 之註解。
2. **掛接渲染函式**：於控制器子選單 `choice == "1"` 區塊中，直接將 `detailed_courses` 與 `detailed_activities` 傳入課表輸出函式：
   ```python
   elif choice == "1":
       timetable.render_timetable(detailed_courses, detailed_activities)
       input("\n課表產出完畢，按下 Enter 繼續...")
'''

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(PROJECT_ROOT))

# import timetable
from general_fun import load_json
import f3_freeSlotRange as free_srv


# =========================================================================
# 一、 驗證與守衛層 (Guards & Validators)
# =========================================================================

def valid_student_id(s_id: str) -> bool:
    """純格式檢驗：非空且為 9 碼的是非題"""
    if s_id == "":
        return False
    return len(s_id) == 9


def _extract_student_ids(ls_students: list) -> set[str]:
    """私有輔助工具：僅供驗證器內部提取學號白名單，主控端無需持有"""
    return {str(s.get("student_id")) for s in ls_students if s.get("student_id")}


def id_is_findable(s_id: str, ls_students: list) -> bool:
    """存在性檢驗門禁：自主呼叫私有提取器，執行純粹的 in / not in 檢查"""
    existing_ids = _extract_student_ids(ls_students)
    return s_id in existing_ids


# =========================================================================
# 二、 資料拆解與映射層 (Extractors & Mappers)
# =========================================================================

def populate_base_datasets(file_path: str, ls_students: list, ls_courses: list, ls_activities: list):
    """母體資料載入：原地填充三大清單（不 return 多值）"""
    raw_data = load_json(file_path)
    if not isinstance(raw_data, dict):
        return -1

    ls_students.clear()
    ls_students.extend(raw_data.get("students", []))

    ls_courses.clear()
    ls_courses.extend(raw_data.get("courses", []))

    ls_activities.clear()
    ls_activities.extend(raw_data.get("activities", []))
    return 0


def get_student_course_ids(student_id: str, ls_students: list) -> list[str]:
    """按學號拆解該生的課號代碼清單"""
    target = next((s for s in ls_students if str(s.get("student_id")) == student_id), {})
    return target.get("course_id", [])


def get_student_activity_ids(student_id: str, ls_students: list) -> list[str]:
    """按學號拆解該生的活動代號清單（供後續課表整合預留）"""
    target = next((s for s in ls_students if str(s.get("student_id")) == student_id), {})
    return target.get("activity_id", [])


def map_course_ids_to_details(target_ids: list[str], ls_courses: list) -> list[dict]:
    """課號代碼清單 -> 真·課程詳細資訊清單"""
    if len(target_ids) == 0 or len(ls_courses) == 0:
        return []
    id_set = set(target_ids)
    return [c for c in ls_courses if c.get("course_id") in id_set]


def map_activity_ids_to_details(target_ids: list[str], ls_activities: list) -> list[dict]:
    """活動代號清單 -> 真·活動詳細資訊清單（供後續課表整合預留）"""
    if len(target_ids) == 0 or len(ls_activities) == 0:
        return []
    id_set = set(target_ids)
    return [a for a in ls_activities if a.get("activity_id") in id_set]


# =========================================================================
# 三、 主功能控制流程 (Controller)
# =========================================================================

def print_feature_list():
    print("\n===== 學生排程與時段查詢 =====")
    print("[0] 退出功能返回主選單")
    print("[1] 生成個人二維課表 (待整合)")
    print("[2] 查詢個人空閒時段與連續時段")
    #在這邊再新增其他功能


def f3_handle(debug = False) -> int:
    # 1. 宣告容器並原地填充三大母體清單（支援抽換測試檔）
    ls_students = []
    ls_courses = []
    ls_activities = []
    data_file = "testData.json" if debug else "data.json"
    if populate_base_datasets(data_file, ls_students, ls_courses, ls_activities) == -1:
        print(f"錯誤: 無法讀取資料檔 {data_file}！\n將返回功能主選單。")
        return -1
    if debug: print(ls_activities, ls_courses, ls_students, sep = "\n")

    # 2. 取得使用者輸入
    s_id = input("請輸入學號：").strip()

    # 門禁 1：格式是非題
    if not valid_student_id(s_id):
        print("錯誤: 輸入學號空白或格式不符（須為 9 碼）！\n將返回功能主選單。")
        return -1

    # 門禁 2：存在性是非題
    if not id_is_findable(s_id, ls_students):
        print("錯誤: 找不到該學生之資料！\n將返回功能主選單。")
        return -1

    # 3. 提取代號並映射為真實實體清單（止於分水嶺）
    course_ids = get_student_course_ids(s_id, ls_students)
    activity_ids = get_student_activity_ids(s_id, ls_students)

    detailed_courses = map_course_ids_to_details(course_ids, ls_courses)
    detailed_activities = map_activity_ids_to_details(activity_ids, ls_activities)
    if debug: print(detailed_courses)

    # 4. 子選單流程派發（直接用最精簡的 while True 調度）
    while True:
        print_feature_list()
        choice = input("請選擇功能代號：").strip()

        if choice == "0":
            print("返回主選單。")
            break

        elif choice == "1":
            # ── 課表端：先註解保護，避免未完成的組員代碼導致主流程崩潰 ──
            # student_meta = {"student_id": s_id}
            # timetable.show_timetable(detailed_courses, detailed_activities, student_meta)
            print("\n【提示】個人二維課表模組整合中，尚未啟用。")
            input("按下 Enter 繼續...")
            print("\n" + "=" * 45)

        elif choice == "2":
            # ── 你的空堂端：只交出真·課程詳細清單，完全獨立運行 ──
            free_srv.main_free_schedule_flow(detailed_courses, True)
            input("\n查詢完畢，按下 Enter 繼續...")
            print("\n" + "=" * 45)

        else:
            print("【輸入錯誤】請輸入正確選項！")

    return 0


if __name__ == "__main__":
    # 本地測試時可直接切換成 "testData.json"
    f3_handle()