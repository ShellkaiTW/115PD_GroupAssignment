import re

def valid_slot_input(string: str) -> bool:
    """
    時段格式驗證：
    正規表達式收攏於函式內部，符合 [1-7][1-9a-c] 且非空回傳 True，其餘回傳 False
    """
    if string == "":
        return False
    return True if re.match(r"^[1-7][1-9a-c]$", string) is not None else False


def is_slot_range_valid(start_slot: str, end_slot: str, tuple_allslot: tuple) -> bool:
    """
    獨立順序驗證：
    判斷起始時段是否小於等於結束時段（起點不能晚於終點）
    """
    s_idx = tuple_allslot.index(start_slot)
    e_idx = tuple_allslot.index(end_slot)
    return s_idx <= e_idx


def input_slots(tuple_allslot: tuple):
    """
    人機輸入層：
    提示使用者輸入起訖時段代碼，失敗則回傳 None, None（Guard 退出）
    """
    s_slot = input("請輸入起始時段 (例如 11): ").strip()
    e_slot = input("請輸入結束時段 (例如 2c): ").strip()

    # 1. 格式檢查
    if not valid_slot_input(s_slot) or not valid_slot_input(e_slot):
        print("【輸入錯誤】時段格式不符規範（應為 11 至 7c）！")
        return None, None

    # 2. 順序檢查（獨立函式判定）
    if not is_slot_range_valid(s_slot, e_slot, tuple_allslot):
        print("【範圍無效】起始時段不得晚於結束時段！")
        return None, None

    return s_slot, e_slot


def ls_courses_to_ls_occupy(ls_courses: list):
    """
    資料提取層：直觀判斷非空，提取佔用節次並攤平
    """
    if len(ls_courses) == 0:
        return []

    # #refactor: 巢狀推導式攤平已佔用時段，日後可抽成獨立的 slots_extractor 提高可讀性
    occupy_set = {sec for c in ls_courses for sec in c.get("class_time", [])}
    return list(occupy_set)


def get_free_section(ls_occupy_section: list, tuple_allslot: tuple, start_slot: str, end_slot: str) -> list:
    """
    純運算核心層：
    因輸入前已經過完整驗證，保證代碼皆在 tuple_allslot 中，直接切片提取候選範圍
    透過集合差集，只抓取指定範圍內的空堂代碼
    """
    s_idx = tuple_allslot.index(start_slot)
    e_idx = tuple_allslot.index(end_slot)

    # 1. 只截取範圍內的候選時段
    candidate_slots = tuple_allslot[s_idx : e_idx + 1]
    occupy_set = set(ls_occupy_section)

    # 2. 差集過濾出空堂時段
    ls_free_slots = [slot for slot in candidate_slots if slot not in occupy_set]
    return ls_free_slots


def printFreeAndRange(ls_free_slot: list, tuple_allslot: tuple):
    """
    呈現層：
    回歸「地圖初心」的比對邏輯
    拿當前空堂在地圖上的下一格，直接跟 ls_free_slot 的下一格比對：
    - 若兩者相等且同天 -> 必連續，加一槓延續
    - 若不相等（或跨日） -> Unexpected，輸出當前區間並重設起點
    """
    if len(ls_free_slot) == 0:
        print("指定範圍內無可用空閒時段。")
        return

    aggregated_results = []
    start_slot = ls_free_slot[0]
    current_slot = ls_free_slot[0]

    for i in range(len(ls_free_slot) - 1):
        actual_next = ls_free_slot[i + 1]

        # 查完整地圖上的下一格
        map_curr_idx = tuple_allslot.index(current_slot)
        map_next_slot = tuple_allslot[map_curr_idx + 1] if map_curr_idx + 1 < len(tuple_allslot) else None

        # 命中 Expected：地圖下一格剛好是實際清單的下一格，且為同天
        if actual_next == map_next_slot and actual_next[0] == current_slot[0]:
            current_slot = actual_next
        else:
            # 遇到 Unexpected：結算當下最後元素
            if start_slot == current_slot:
                aggregated_results.append(start_slot)
            else:
                aggregated_results.append(f"{start_slot}-{current_slot}")

            start_slot = actual_next
            current_slot = actual_next

    # 結算最後一段收尾
    if start_slot == current_slot:
        aggregated_results.append(start_slot)
    else:
        aggregated_results.append(f"{start_slot} - {current_slot}")

    # 印出結果
    print("連續空閒時段查詢結果：")
    for idx, item in enumerate(aggregated_results, start=1):
        print(f" [{idx}] {item}")


def main_free_schedule_flow(student_courses: list, debug = False):
    """
    主控流程：
    完整地圖 tuple_allslot 在內部生成，向下傳入各零件，外部零殘留
    """
    # 局部生成標準 84 格時段地圖 (11 到 7c)
    tuple_allslot = tuple(
        f"{d}{s}"
        for d in ('1', '2', '3', '4', '5', '6', '7')
        for s in ('1', '2', '3', '4', '5', '6', '7', '8', '9', 'a', 'b', 'c')
    )

    # 1. 取得使用者輸入（傳入地圖供防呆驗證）
    s_slot, e_slot = input_slots(tuple_allslot)
    if s_slot is None or e_slot is None: return -1

    # 2. 攤平課程佔用清單
    ls_occupy = ls_courses_to_ls_occupy(student_courses)
    if debug: print(ls_occupy)

    # 3. 差集運算（只抓範圍內）
    ls_free = get_free_section(ls_occupy, tuple_allslot, s_slot, e_slot)
    if debug: print(ls_free)

    # 4. 比對完整地圖並輸出連續時段
    printFreeAndRange(ls_free, tuple_allslot)