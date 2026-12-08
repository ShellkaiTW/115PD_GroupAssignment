def check_time_conflicts(
    schedule: list,
    unavailable_times: list,
) -> bool:
    """
    單元 2 (Green)：以雙層迴圈檢查禁止時段與兩兩課程間是否衝堂。
    """
    # 1. 先檢查每門課是否踩到禁止上課時段
    for course in schedule:
        for slot in course.get("class_time", []):
            norm_slot = str(slot).strip().lower()
            for banned in unavailable_times:
                if norm_slot == str(banned).strip().lower():
                    return False

    # 2. 兩兩比對課表內的課程是否有重疊時段
    n = len(schedule)
    for i in range(n):
        times_i = schedule[i].get("class_time", [])
        for j in range(i + 1, n):
            times_j = schedule[j].get("class_time", [])
            for t1 in times_i:
                for t2 in times_j:
                    if str(t1).strip().lower() == str(t2).strip().lower():
                        return False

    return True
