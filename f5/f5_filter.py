import os
import sys

# 確保可匯入根目錄的 general_fun.py
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(CURRENT_DIR)
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from general_fun import credit_input, class_time_input

# 嘗試從 general_fun 匯入 find_time_overlap，若原檔案有相容性問題則使用安全備援
try:
    from general_fun import find_time_overlap as _gf_time_overlap
except ImportError:
    _gf_time_overlap = None


def check_time_overlap(times_a: list, times_b: list) -> list:
    """回傳兩個時段列表重疊的時段清單（統一回傳格式以利除錯）"""
    if _gf_time_overlap is not None:
        try:
            res = _gf_time_overlap(times_a, times_b)
            if isinstance(res, list):
                return res
            if isinstance(res, set):
                return sorted(list(res))
        except Exception:
            pass
    return [t for t in times_a if t in set(times_b)]


# =========================================================
# 第一部分：核心純邏輯函式 (無 input/print，供單元測試與 F7 直接呼叫)
# =========================================================

def evaluate_course_feasibility(all_courses: list, conditions: dict) -> dict:
    """
    F5 多條件課程篩選與可行性檢查核心函式
    :param all_courses: data["courses"] 課程字典列表
    :param conditions: 篩選條件字典，格式如下：
        {
            "required_ids": ["CS101", "MA101"],  # 必修課程清單
            "desired_ids": ["EE101"],            # 希望修習課程清單
            "credits_min": 9.0,                  # 最低學分下限
            "credits_max": 15.0,                 # 最高學分上限
            "unavailable_times": ["11", "12"],   # 不可上課時段
            "preferred_days": ["2", "3"]         # 偏好上課星期 (1~7)
        }
    :return: {
        "is_feasible": bool,
        "candidate_courses": list,
        "errors": list
    }
    """
    errors = []
    required_ids = conditions.get("required_ids", [])
    desired_ids = conditions.get("desired_ids", [])
    credits_min = float(conditions.get("credits_min", 0.0))
    credits_max = float(conditions.get("credits_max", 99.0))
    unavailable_times = conditions.get("unavailable_times", [])
    preferred_days = conditions.get("preferred_days", [])

    # 1. 檢查學分上下限是否自相矛盾
    if credits_min < 0 or credits_max < 0:
        errors.append("條件矛盾：學分上下限不得為負數")
    if credits_min > credits_max:
        errors.append(f"條件矛盾：最低學分 ({credits_min}) 大於最高學分 ({credits_max})")

    course_map = {c["course_id"]: c for c in all_courses}

    # 2. 檢查必修課程可行性（是否存在、是否額滿、是否撞禁止時段、必修間是否互衝、必修總學分是否超標）
    occupied_by_required = {}  # {時段: 課程ID}
    required_credits_sum = 0.0

    for req_id in required_ids:
        if req_id not in course_map:
            errors.append(f"條件錯誤：指定的必修課程 {req_id} 不存在於課程資料庫中")
            continue

        course = course_map[req_id]
        enrolled = int(course.get("enrolled", 0))
        limit = int(course.get("member_limit", 0))
        c_times = course.get("class_time", [])
        c_credits = float(course.get("credits", 0))

        # 檢查必修是否額滿
        if enrolled >= limit:
            errors.append(
                f"課程額滿：必修課程 {req_id} ({course.get('course_name', '')}) 人數已滿 ({enrolled}/{limit})"
            )

        # 檢查必修是否落在不可上課時段
        overlap_unavail = check_time_overlap(c_times, unavailable_times)
        if overlap_unavail:
            errors.append(
                f"條件矛盾：必修課程 {req_id} 的上課時段 {overlap_unavail} 落在不可上課時段內"
            )

        # 檢查必修課之間是否彼此衝堂
        for t in c_times:
            if t in occupied_by_required:
                prev_id = occupied_by_required[t]
                errors.append(
                    f"條件矛盾：必修課程 {req_id} 與必修課程 {prev_id} 於時段 {t} 發生衝堂"
                )
            else:
                occupied_by_required[t] = req_id

        required_credits_sum += c_credits

    # 檢查必修總學分是否超過學分上限
    if required_credits_sum > credits_max:
        errors.append(
            f"條件矛盾：必修課程總學分 ({required_credits_sum}) 已超過最高學分上限 ({credits_max})"
        )

    # 3. 篩選候選課程清單（剔除額滿、剔除不可上課時段、剔除與必修課衝堂的非必修課）
    candidate_courses = []
    required_set = set(required_ids)
    desired_set = set(desired_ids)
    preferred_day_set = set(preferred_days)

    for course in all_courses:
        cid = course["course_id"]
        enrolled = int(course.get("enrolled", 0))
        limit = int(course.get("member_limit", 0))
        c_times = course.get("class_time", [])

        # 剔除額滿課程
        if enrolled >= limit:
            continue

        # 剔除落在不可上課時段的課程
        if check_time_overlap(c_times, unavailable_times):
            continue

        # 若不是必修課，但與已指定的必修課時段衝堂，也無法選修，直接剔除
        if cid not in required_set:
            if any(t in occupied_by_required for t in c_times):
                continue

        # 建立候選課程結構並標記優先屬性，供後續 F7 排課演算法使用
        course_info = course.copy()
        course_info["is_user_required"] = (cid in required_set) or bool(course.get("is_required", 0))
        course_info["is_user_desired"] = cid in desired_set
        course_info["matches_preferred_day"] = any(
            len(t) >= 1 and t[0] in preferred_day_set for t in c_times
        )
        candidate_courses.append(course_info)

    # 依優先度排序候選課程：必修 > 期望修習 > 符合偏好星期 > 一般課程
    candidate_courses.sort(
        key=lambda c: (
            not c["is_user_required"],
            not c["is_user_desired"],
            not c["matches_preferred_day"],
            c["course_id"]
        )
    )

    # 4. 檢查候選課程總學分是否能滿足最低學分要求
    max_possible_credits = sum(float(c.get("credits", 0)) for c in candidate_courses)
    if max_possible_credits < credits_min:
        errors.append(
            f"無法滿足最低學分：扣除額滿與衝突時段後，可行候選課程總學分僅 {max_possible_credits} 學分，低於最低學分要求 ({credits_min} 學分)"
        )

    is_feasible = len(errors) == 0

    return {
        "is_feasible": is_feasible,
        "candidate_courses": candidate_courses if is_feasible else [],
        "errors": errors
    }


# =========================================================
# 第二部分：CLI 互動輸入與顯示邏輯 (調用 general_fun.py)
# =========================================================

def _input_course_id_list(prompt_text: str, all_courses: list) -> list:
    """輔助輸入課程代號清單，檢查代號是否存在，支援輸入 0 或 Enter 結束"""
    course_ids = []
    valid_ids = {c["course_id"] for c in all_courses}
    print(prompt_text)

    while True:
        cid = input("請輸入課程編號（直接按 Enter 或輸入 0 結束）：\n").strip().upper()
        if cid == "" or cid == "0":
            break
        if cid not in valid_ids:
            print(f"【錯誤】課程代號 {cid} 不存在於現有課程中，請重新輸入！")
            continue
        if cid in course_ids:
            print(f"【重複輸入】課程 {cid} 已經在清單中了！")
            continue
        course_ids.append(cid)
        print(f"✔ 已加入課程：{cid} (目前清單: {course_ids})")

    return course_ids


def _input_preferred_days() -> list:
    """輔助輸入偏好上課星期 (1~7)"""
    days_list = []
    valid_days = "1234567"
    print("請設定偏好上課星期 (1~7，直接按 Enter 或輸入 0 結束)")

    while True:
        day = input("請輸入偏好星期 (1~7)：\n").strip()
        if day == "" or day == "0":
            break
        if len(day) != 1 or day not in valid_days:
            print("【格式錯誤】星期只能輸入 1 到 7 的單一數字！")
            continue
        if day in days_list:
            print(f"【重複輸入】星期 {day} 已經在清單中了！")
            continue
        days_list.append(day)
        print(f"✔ 已加入偏好星期：{day} (目前清單: {days_list})")

    return days_list


def _display_feasibility_result(result: dict):
    """格式化印出 F5 篩選與可行性檢查結果"""
    print("\n" + "-" * 42)
    print("         F5 篩選與可行性檢查結果")
    print("-" * 42)

    if result["is_feasible"]:
        candidates = result["candidate_courses"]
        total_cred = sum(float(c.get("credits", 0)) for c in candidates)
        print(f"✔ 【可行】選課條件檢查通過！")
        print(f"共篩選出 {len(candidates)} 門可行候選課程（候選池總學分：{total_cred}）：\n")
        for c in candidates:
            tags = []
            if c.get("is_user_required"):
                tags.append("必修")
            if c.get("is_user_desired"):
                tags.append("期望")
            if c.get("matches_preferred_day"):
                tags.append("偏好星期")
            tag_str = f"[{'/'.join(tags)}]" if tags else "[一般]"

            print(
                f"  {tag_str:<12} {c['course_id']} {c['course_name']} | "
                f"學分:{c['credits']} | 人數:{c['enrolled']}/{c['member_limit']} | "
                f"時段:{c['class_time']} | 教室:{c.get('class_room', '未定')}"
            )
    else:
        print("✖ 【不可行】選課條件無法達成，失敗原因如下：")
        for idx, err in enumerate(result["errors"], 1):
            print(f"  {idx}. {err}")
    print("-" * 42)


def filter_by_custom_process(full_data: dict):
    """模式 2：自訂所有選課條件進行篩選"""
    all_courses = full_data.get("courses", [])
    if not all_courses:
        print("【錯誤】目前系統內無任何課程資料！")
        return None

    print("\n請依指示輸入篩選條件（在學分或時段輸入 'q' 可取消並返回選單）：")

    # 調用 general_fun.py 的 credit_input
    credits_min = credit_input("請輸入最低學分下限（必填）：\n", allow_null_string=False)
    if credits_min == "":
        print("已取消輸入。")
        return None

    credits_max = credit_input("請輸入最高學分上限（必填）：\n", allow_null_string=False)
    if credits_max == "":
        print("已取消輸入。")
        return None

    while float(credits_min) > float(credits_max):
        print("【錯誤】最低學分下限不可大於最高學分上限，請重新輸入！")
        credits_min = credit_input("請重新輸入最低學分下限：\n", allow_null_string=False)
        credits_max = credit_input("請重新輸入最高學分上限：\n", allow_null_string=False)

    # 調用 general_fun.py 的 class_time_input
    print("\n--- 設定不可上課時段 (留空直接按 Enter 代表無限制) ---")
    unavailable_times = class_time_input(
        "請輸入不可上課時段（如 11、42，直接按 Enter 結束）：\n", allow_null_string=True
    )
    if unavailable_times == "":
        unavailable_times = []

    print("\n--- 設定必修課程清單 ---")
    required_ids = _input_course_id_list("請依序輸入必修課程代號：", all_courses)

    print("\n--- 設定希望修習課程清單 ---")
    desired_ids = _input_course_id_list("請依序輸入希望修習課程代號：", all_courses)

    print("\n--- 設定偏好上課星期 ---")
    preferred_days = _input_preferred_days()

    conditions = {
        "required_ids": required_ids,
        "desired_ids": desired_ids,
        "credits_min": float(credits_min),
        "credits_max": float(credits_max),
        "unavailable_times": unavailable_times,
        "preferred_days": preferred_days
    }

    result = evaluate_course_feasibility(all_courses, conditions)
    _display_feasibility_result(result)
    return result


def filter_by_student_process(full_data: dict):
    """模式 1：讀取現有學生的學分上下限與既有必修，再補充篩選條件"""
    students = full_data.get("students", [])
    all_courses = full_data.get("courses", [])

    if not students:
        print("【錯誤】目前系統內無任何學生資料！")
        return None

    student_map = {s["student_id"]: s for s in students}
    target_id = input("請輸入學生學號（輸入 'q' 返回）：\n").strip()
    if target_id.lower() == "q":
        return None

    while target_id not in student_map:
        print(f"【錯誤】找不到學號 {target_id}！")
        target_id = input("請重新輸入學生學號（或輸入 'q' 返回）：\n").strip()
        if target_id.lower() == "q":
            return None

    stu = student_map[target_id]
    credits_min = float(stu.get("credits_min", 0))
    credits_max = float(stu.get("credits_max", 25))
    print(
        f"\n✔ 已載入學生：{stu.get('name', '')} ({target_id}) | "
        f"學分下限：{credits_min} | 學分上限：{credits_max}"
    )

    # 調用 general_fun.py 的 class_time_input 讓學生設定不可上課時段
    print("\n--- 設定不可上課時段 (留空直接按 Enter 代表無限制) ---")
    unavailable_times = class_time_input(
        "請輸入不可上課時段（如 11、42，直接按 Enter 結束）：\n", allow_null_string=True
    )
    if unavailable_times == "":
        unavailable_times = []

    print("\n--- 設定必修課程清單 ---")
    required_ids = _input_course_id_list("請依序輸入必修課程代號：", all_courses)

    print("\n--- 設定希望修習課程清單 ---")
    desired_ids = _input_course_id_list("請依序輸入希望修習課程代號：", all_courses)

    print("\n--- 設定偏好上課星期 ---")
    preferred_days = _input_preferred_days()

    conditions = {
        "required_ids": required_ids,
        "desired_ids": desired_ids,
        "credits_min": credits_min,
        "credits_max": credits_max,
        "unavailable_times": unavailable_times,
        "preferred_days": preferred_days
    }

    result = evaluate_course_feasibility(all_courses, conditions)
    _display_feasibility_result(result)
    return result
