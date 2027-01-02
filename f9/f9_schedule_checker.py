import re


def calc_break_minutes(prev_slot: str, next_slot: str) -> int:
    offset = 0
    night_slot_to_int = lambda slot: {"a" : 10, "b" : 11, "c" : 12}.get(slot, "")
    # if (re.match(r"^[1-7][1-9a-c]$", prev_slot) is None) or (re.match(r"^[1-7][1-9a-c]$", next_slot) is None): 
        # raise ValueError
    if (prev_slot[0] != next_slot[0]): return -1
    if (prev_slot[-1] in "abc"): night_slot_to_int(prev_slot[-1])
    else: int_prev_slot = int(prev_slot)
    if (next_slot[-1] in "abc"): night_slot_to_int(next_slot[-1])
    else: int_next_slot = int(next_slot)
    # if int_prev_slot > int_next_slot: return 0
    if (int_prev_slot <= 4) and (int_next_slot >= 5): offset += 50 #多50分鐘
    if (int_prev_slot <= 9) and (int_next_slot >= 10): offset += 20 #多20分鐘
    if (int_prev_slot <= 10) and (int_next_slot >= 11): offset -= 10 #沒下課少十分鐘
    return offset + 10 * (int_next_slot - int_prev_slot)


def check_schedule_travel_time(
        schedule: list[dict], 
        graph: dict[str, dict[str, int]], 
        room_map: dict[str, str]) -> dict:
    classroom_to_building = lambda classroom : room_map.get(classroom, "")
    segments_data = list().copy()
    conflict_data = list().copy()
    for ptr in range(len(schedule) - 1):
        prev_class = schedule[ptr]
        next_class = schedule[ptr + 1]
        from_building = classroom_to_building(prev_class["class_room"])
        to_building = classroom_to_building(next_class["class_room"])
        time_requied = calc_break_minutes((prev_class.get("class_time", []))[-1], (next_class.get("class_time", []))[0])
        if time_requied == -1: continue #-1: different days class
        time_need = 0 if from_building == to_building else graph.get(from_building).get(to_building, -1) #-1: place can't reach
        if (time_need > time_requied) or (time_need == -1): conflict_data.append(
            {

            }
        )


    return {
        "is_feasible" : len(conflict_data) == 0
    }
