
PERIOD_INDEX_MAP = {p: idx for idx, p in enumerate("123456789abc")}


def _group_day_period_indices(schedule: list) -> dict:

    day_periods = {}
    for course in schedule:
        for raw_slot in course.get("class_time", []):
            slot = str(raw_slot).strip().lower()
            if len(slot) >= 2 and slot[1] in PERIOD_INDEX_MAP:
                day_periods.setdefault(slot[0], set()).add(PERIOD_INDEX_MAP[slot[1]])
    return day_periods


def calc_gaps_and_preference_ratio(
    schedule: list,
    preferred_ids: list = None,
) -> tuple:
   
    if not schedule:
        return 0, 0.0

    day_periods = _group_day_period_indices(schedule)
    total_gaps = sum(
        (max(indices) - min(indices) + 1) - len(indices)
        for indices in day_periods.values()
    )

    preferred_set = set(preferred_ids or [])
    total_credits = sum(float(c.get("credits", 0)) for c in schedule)
    if total_credits <= 0.0 or not preferred_set:
        return total_gaps, 0.0

    pref_credits = sum(
        float(c.get("credits", 0))
        for c in schedule
        if c.get("course_id") in preferred_set
    )
    return total_gaps, pref_credits / total_credits


from f7_searcher import calc_days_and_early_classes


DEFAULT_WEIGHTS = {
    "days": 8.0,  
    "gaps": 5.0,    
    "early": 10.0, 
    "pref": 0.3,    
    "conc": 0.2,    
}


def resolve_weights(custom_weights: dict = None) -> dict:

    merged = DEFAULT_WEIGHTS.copy()
    if custom_weights:
        for key in DEFAULT_WEIGHTS:
            if key in custom_weights and custom_weights[key] is not None:
                merged[key] = float(custom_weights[key])
    return merged


def _calc_concentration_ratio(schedule: list, preferred_days: list = None) -> float:
  
    day_periods = _group_day_period_indices(schedule)
    total_slots = sum(len(idxs) for idxs in day_periods.values())
    if total_slots == 0:
        return 0.0

    if preferred_days:
        pref_day_set = {str(d).strip() for d in preferred_days}
        matched_slots = sum(len(idxs) for d, idxs in day_periods.items() if d in pref_day_set)
        return matched_slots / total_slots

    total_span = sum((max(idxs) - min(idxs) + 1) for idxs in day_periods.values())
    return total_slots / total_span if total_span > 0 else 0.0


def evaluate_single_schedule(
    schedule: list,
    preferred_ids: list = None,
    weights: dict = None,
    preferred_days: list = None,
) -> dict:
  
    w = resolve_weights(weights)
    school_days, early_classes = calc_days_and_early_classes(schedule)
    total_gaps, pref_ratio = calc_gaps_and_preference_ratio(schedule, preferred_ids)
    conc_ratio = _calc_concentration_ratio(schedule, preferred_days)
    total_credits = sum(float(c.get("credits", 0)) for c in schedule)

    raw_score = (
        100.0
        - w["days"] * school_days
        - w["gaps"] * total_gaps
        - w["early"] * early_classes
        + w["pref"] * (pref_ratio * 100.0)
        + w["conc"] * (conc_ratio * 100.0)
    )

    return {
        "schedule": schedule,
        "score": round(raw_score, 2),
        "metrics": {
            "total_credits": total_credits,
            "school_days": school_days,
            "early_classes": early_classes,
            "total_gaps": total_gaps,
            "pref_ratio": round(pref_ratio, 4),
            "conc_ratio": round(conc_ratio, 4),
        },
    }


def score_and_rank_schedules(
    schedules: list,
    preferred_ids: list = None,
    weights: dict = None,
    preferred_days: list = None,
) -> list:
   
    if not schedules:
        return []

    resolved_w = resolve_weights(weights)
    evaluated = [
        evaluate_single_schedule(sched, preferred_ids, resolved_w, preferred_days)
        for sched in schedules
    ]

    evaluated.sort(
        key=lambda item: (
            -item["score"],
            -item["metrics"]["total_credits"],
            tuple(sorted(c.get("course_id", "") for c in item["schedule"])),
        )
    )
    return evaluated
