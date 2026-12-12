def normalize_schedules(all_time_table: list):
    return set(tuple(sorted(each_time_table)) for each_time_table in all_time_table)

def verify_consistency(exhaustive_result: dict, backtracking_result: dict):
    is_all_finished = (not exhaustive_result["timed_out"]) and (not backtracking_result["timed_out"])
    is_all_timeout = exhaustive_result["timed_out"] and backtracking_result["timed_out"]
    set_ex = normalize_schedules(exhaustive_result["feasible_schedules"])
    set_bt = normalize_schedules(backtracking_result["feasible_schedules"])
    if is_all_finished:
        if set_ex == set_bt:
            status = "matched"
            is_consistent = True
        else:
            status = "mismatch"
            is_consistent = False
    else:
        status = "partial_due_to_timeout"
        if is_all_timeout: is_consistent = True
        elif exhaustive_result["timed_out"]: is_consistent = set_bt >= set_ex
        else: is_consistent = set_ex >= set_bt

    return {
        "is_consistent" : is_consistent,
        "status" : status,
         "only_in_exhaustive" : sorted([list(each_time_table) for each_time_table in (set_ex - set_bt)]),
         "only_in_backtracking" : sorted([list(each_time_table) for each_time_table in (set_bt - set_ex)])
    }