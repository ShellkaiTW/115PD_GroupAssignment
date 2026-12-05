"""
F7 課表偏好指標計算與加權排序模組
狀態：Green
"""


def calc_gaps_and_preference_ratio(
    schedule: list,
    preferred_ids: list = None,
) -> tuple:
    """
    單元 5 (Green)：使用多層迴圈逐日排序節次索引計算中間空堂，並計算偏好學分佔比。
    """
    if preferred_ids is None:
        preferred_ids = []

    period_order = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "a", "b", "c"]
    days = ["1", "2", "3", "4", "5", "6", "7"]

    # 1. 逐日收集上課節次位置並排序計算中間空堂
    total_gaps = 0
    for d in days:
        day_indices = []
        for course in schedule:
            for raw_slot in course.get("class_time", []):
                slot = str(raw_slot).strip().lower()
                if len(slot) >= 2 and slot[0] == d:
                    p = slot[1]
                    if p in period_order:
                        idx = period_order.index(p)
                        if idx not in day_indices:
                            day_indices.append(idx)

        day_indices.sort()
        for i in range(len(day_indices) - 1):
            gap = day_indices[i + 1] - day_indices[i] - 1
            if gap > 0:
                total_gaps = total_gaps + gap

    # 2. 計算偏好課程學分比例
    total_credits = 0.0
    preferred_credits = 0.0
    for course in schedule:
        cred = float(course.get("credits", 0))
        total_credits = total_credits + cred
        if course.get("course_id") in preferred_ids:
            preferred_credits = preferred_credits + cred

    if total_credits == 0.0 or len(preferred_ids) == 0:
        pref_ratio = 0.0
    else:
        pref_ratio = preferred_credits / total_credits

    return (total_gaps, pref_ratio)
