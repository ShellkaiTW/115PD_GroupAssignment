def normalize_schedules(all_time_table: list):
    return set(tuple(sorted(each_time_table)) for each_time_table in all_time_table)

def verify_consistency(exhaustive_result: dict, backtracking_result: dict):
    is_all_finished = (not exhaustive_result["timed_out"]) and (not backtracking_result["timed_out"])
    if is_all_finished:
        set_ex = normalize_schedules(exhaustive_result["feasible_schedules"])
        set_bt = normalize_schedules(backtracking_result["feasible_schedules"])
        if set_ex == set_bt: status = "matched"
        else: status = "mismatch"
    else:
        status = "partial_due_to_timeout"
    return {
        "status" : status
    }
