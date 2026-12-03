"""
F7 驗證模組
狀態：Green
"""

def check_basic_requirements(
    schedule: list,
    required_ids: list,
    credits_min: float,
    credits_max: float,
) -> bool:
    """
    單元 1：檢查課表是否納入所有必修、總學分介於上下限之間、且不包含額滿課程。
    """
    # 1. 收集目前已選課程代號，並檢查是否有重複選課
    selected_ids = []
    for course in schedule:
        cid = course.get("course_id")
        if cid in selected_ids:
            return False
        selected_ids.append(cid)

    # 2. 檢查所有必修課是否皆已納入
    for req_id in required_ids:
        if req_id not in selected_ids:
            return False

    # 3. 檢查是否有任何課程已經額滿
    for course in schedule:
        if "member_limit" in course:
            enrolled = int(course.get("enrolled", 0))
            limit = int(course["member_limit"])
            if enrolled >= limit:
                return False

    # 4. 計算總學分並檢查是否介於上下限之間
    total_credits = 0.0
    for course in schedule:
        total_credits = total_credits + float(course.get("credits", 0))

    if total_credits < float(credits_min):
        return False
    if total_credits > float(credits_max):
        return False

    return True
