def _normalize_slots(slots: list) -> list:
    return [str(slot).strip().lower() for slot in slots if str(slot).strip()]

def check_time_conflicts(
    schedule: list,
    unavailable_times: list,
) -> bool:
    """
    使用集合 (set) 在單次走訪中完成禁排過濾與衝堂檢查，將時間複雜度由 O(N^2 * T^2) 優化為 O(N * T)。
    """
    forbidden_set = set(_normalize_slots(unavailable_times))
    occupied_slots = set()

    for course in schedule:
        for slot in _normalize_slots(course.get("class_time", [])):
            if slot in forbidden_set or slot in occupied_slots:
                return False
            occupied_slots.add(slot)

    return True
